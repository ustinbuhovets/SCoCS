import json
import logging
import requests
from datetime import date, timedelta
from statistics import mean, median

from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.db.models import Count, Sum, Avg, Q
from django.http import JsonResponse, HttpResponseForbidden
from django.shortcuts import render, get_object_or_404, redirect
from django.utils import timezone
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.conf import settings

from .models import (
    Animal, AnimalFamily, AnimalSpecies, FeedType, Country,
    Complex, Premises, Position, Staff, FeedingSchedule
)
from .forms import AnimalForm, AnimalFilterForm, FeedingScheduleForm, StaffSearchForm

logger = logging.getLogger('zoo')


# ─────────────────────────────────────────────────────────────
# Home page
# ─────────────────────────────────────────────────────────────

def home(request):
    """Главная страница."""
    logger.info(f'Home page accessed by {request.user}')
    from pages.models import Article
    latest_article = Article.objects.filter(is_published=True).first()
    recent_animals = Animal.objects.filter(is_active=True).select_related(
        'species', 'premises'
    ).order_by('-admission_date')[:4]
    total_animals = Animal.objects.filter(is_active=True).count()
    total_species = AnimalSpecies.objects.count()
    total_complexes = Complex.objects.count()

    # Погода через Open-Meteo API (бесплатно, без ключа)
    weather = _get_weather()

    context = {
        'latest_article': latest_article,
        'recent_animals': recent_animals,
        'total_animals': total_animals,
        'total_species': total_species,
        'total_complexes': total_complexes,
        'weather': weather,
    }
    return render(request, 'home.html', context)


def _get_weather():
    """Получить погоду через Open-Meteo API (бесплатно)."""
    try:
        url = (
            f'https://api.open-meteo.com/v1/forecast'
            f'?latitude={settings.ZOO_LATITUDE}'
            f'&longitude={settings.ZOO_LONGITUDE}'
            f'&current=temperature_2m,weather_code,wind_speed_10m,relative_humidity_2m'
            f'&timezone={settings.ZOO_TIMEZONE}'
        )
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            current = data.get('current', {})
            code = current.get('weather_code', 0)
            return {
                'temp': round(current.get('temperature_2m', 0), 1),
                'wind': round(current.get('wind_speed_10m', 0), 1),
                'humidity': current.get('relative_humidity_2m', 0),
                'description': _weather_code_to_text(code),
                'icon': _weather_code_to_icon(code),
                'city': settings.ZOO_CITY_NAME,
            }
    except Exception as e:
        logger.warning(f'Weather API error: {e}')
    return None


def _weather_code_to_text(code):
    mapping = {
        0: 'Ясно', 1: 'Преимущественно ясно', 2: 'Переменная облачность',
        3: 'Пасмурно', 45: 'Туман', 48: 'Изморозь', 51: 'Лёгкая морось',
        53: 'Умеренная морось', 55: 'Сильная морось', 61: 'Небольшой дождь',
        63: 'Умеренный дождь', 65: 'Сильный дождь', 71: 'Лёгкий снег',
        73: 'Умеренный снег', 75: 'Сильный снег', 80: 'Ливень',
        95: 'Гроза', 96: 'Гроза с градом',
    }
    return mapping.get(code, 'Переменная погода')


def _weather_code_to_icon(code):
    if code == 0:
        return '☀️'
    if code in (1, 2):
        return '🌤️'
    if code == 3:
        return '☁️'
    if code in (45, 48):
        return '🌫️'
    if code in range(51, 68):
        return '🌧️'
    if code in range(71, 78):
        return '❄️'
    if code in range(80, 83):
        return '⛈️'
    if code >= 95:
        return '⛈️'
    return '🌡️'


# ─────────────────────────────────────────────────────────────
# Animal CRUD
# ─────────────────────────────────────────────────────────────

def animal_list(request):
    """Список животных с поиском, фильтрацией и сортировкой."""
    logger.debug(f'Animal list accessed. GET params: {request.GET}')
    form = AnimalFilterForm(request.GET)
    queryset = Animal.objects.filter(is_active=True).select_related(
        'species', 'species__family', 'premises', 'premises__complex', 'caretaker'
    ).prefetch_related('habitat_countries', 'feed_types')

    # Построение динамических choices
    from .models import AnimalFamily, Complex as ZooComplex
    families = [('', 'Все семейства')] + [(f.pk, f.name) for f in AnimalFamily.objects.all()]
    complexes = [('', 'Все комплексы')] + [(c.pk, c.name) for c in ZooComplex.objects.all()]
    form.fields['family'].choices = families
    form.fields['complex'].choices = complexes

    if form.is_valid():
        q = form.cleaned_data.get('q', '').strip()
        family = form.cleaned_data.get('family')
        complex_id = form.cleaned_data.get('complex')
        continent = form.cleaned_data.get('continent')
        recent_only = form.cleaned_data.get('recent_only')
        sort = form.cleaned_data.get('sort') or 'name'

        if q:
            queryset = queryset.filter(
                Q(name__icontains=q) |
                Q(species__name__icontains=q) |
                Q(species__family__name__icontains=q) |
                Q(description__icontains=q)
            )
        if family:
            queryset = queryset.filter(species__family_id=family)
        if complex_id:
            queryset = queryset.filter(premises__complex_id=complex_id)
        if continent:
            queryset = queryset.filter(species__continent=continent)
        if recent_only:
            six_months_ago = date.today() - timedelta(days=180)
            queryset = queryset.filter(admission_date__gte=six_months_ago)
        queryset = queryset.order_by(sort)
    else:
        queryset = queryset.order_by('name')

    paginator = Paginator(queryset, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'form': form,
        'total_count': queryset.count(),
    }
    return render(request, 'zoo/animal_list.html', context)


def animal_detail(request, pk):
    """Детальная страница животного + Wikipedia API."""
    animal = get_object_or_404(
        Animal.objects.select_related(
            'species', 'species__family', 'premises', 'premises__complex', 'caretaker'
        ).prefetch_related('habitat_countries', 'feed_types', 'feeding_schedules__feed_type'),
        pk=pk
    )
    logger.info(f'Animal detail viewed: {animal.name} (pk={pk})')

    # Wikipedia API (бесплатно, без ключа)
    wiki_data = _get_wikipedia_info(animal.species)

    # Другие животные в том же помещении
    same_premises_animals = Animal.objects.filter(
        premises=animal.premises, is_active=True
    ).exclude(pk=pk).select_related('species')[:6]

    # Расписание кормления
    feeding = animal.feeding_schedules.select_related('feed_type').order_by('day_of_week', 'time')

    context = {
        'animal': animal,
        'wiki_data': wiki_data,
        'same_premises_animals': same_premises_animals,
        'feeding': feeding,
    }
    return render(request, 'zoo/animal_detail.html', context)


def _get_wikipedia_info(species):
    """Получить краткую справку из Wikipedia API."""
    title = species.wikipedia_title or species.name
    if not title:
        return None
    try:
        url = f'https://en.wikipedia.org/api/rest_v1/page/summary/{title.replace(" ", "_")}'
        resp = requests.get(url, timeout=5, headers={'User-Agent': 'ZooProject/1.0'})
        if resp.status_code == 200:
            data = resp.json()
            return {
                'extract': data.get('extract', ''),
                'url': data.get('content_urls', {}).get('desktop', {}).get('page', ''),
                'thumbnail': data.get('thumbnail', {}).get('source', ''),
            }
    except Exception as e:
        logger.warning(f'Wikipedia API error for {title}: {e}')
    return None


@login_required
def animal_create(request):
    """Создание нового животного (только суперпользователь)."""
    if not request.user.is_superuser:
        messages.error(request, 'Недостаточно прав для создания животного.')
        return redirect('animal_list')
    if request.method == 'POST':
        form = AnimalForm(request.POST, request.FILES)
        if form.is_valid():
            animal = form.save()
            logger.info(f'Animal created: {animal.name} by {request.user.username}')
            messages.success(request, f'Животное «{animal.name}» успешно добавлено!')
            return redirect('animal_detail', pk=animal.pk)
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = AnimalForm()
    return render(request, 'zoo/animal_form.html', {'form': form, 'title': 'Добавить животное'})


@login_required
def animal_update(request, pk):
    """Редактирование животного."""
    animal = get_object_or_404(Animal, pk=pk)
    if not request.user.is_superuser:
        messages.error(request, 'Недостаточно прав.')
        return redirect('animal_detail', pk=pk)
    if request.method == 'POST':
        form = AnimalForm(request.POST, request.FILES, instance=animal)
        if form.is_valid():
            form.save()
            logger.info(f'Animal updated: {animal.name} by {request.user.username}')
            messages.success(request, f'Данные животного «{animal.name}» обновлены.')
            return redirect('animal_detail', pk=pk)
        else:
            messages.error(request, 'Исправьте ошибки в форме.')
    else:
        form = AnimalForm(instance=animal)
    return render(request, 'zoo/animal_form.html', {
        'form': form,
        'title': f'Редактировать: {animal.name}',
        'animal': animal,
    })


@login_required
def animal_delete(request, pk):
    """Удаление животного."""
    animal = get_object_or_404(Animal, pk=pk)
    if not request.user.is_superuser:
        messages.error(request, 'Недостаточно прав.')
        return redirect('animal_detail', pk=pk)
    if request.method == 'POST':
        name = animal.name
        animal.delete()
        logger.warning(f'Animal deleted: {name} by {request.user.username}')
        messages.success(request, f'Животное «{name}» удалено.')
        return redirect('animal_list')
    return render(request, 'zoo/animal_confirm_delete.html', {'animal': animal})


# ─────────────────────────────────────────────────────────────
# Premises
# ─────────────────────────────────────────────────────────────

def premises_list(request):
    """Список помещений."""
    complexes = Complex.objects.prefetch_related(
        'premises', 'premises__animals'
    ).annotate(premises_count=Count('premises'))
    context = {'complexes': complexes}
    return render(request, 'zoo/premises_list.html', context)


def premises_detail(request, pk):
    """Детальная страница помещения."""
    premises = get_object_or_404(
        Premises.objects.select_related('complex').prefetch_related(
            'animals__species', 'animals__caretaker', 'staff__position'
        ),
        pk=pk
    )
    animals = premises.animals.filter(is_active=True).select_related('species', 'caretaker')
    staff = premises.staff.filter(is_active=True).select_related('position')
    context = {'premises': premises, 'animals': animals, 'staff': staff}
    return render(request, 'zoo/premises_detail.html', context)


# ─────────────────────────────────────────────────────────────
# Staff (only for superuser / staff themselves)
# ─────────────────────────────────────────────────────────────

@login_required
def staff_list(request):
    """Список сотрудников с поиском по комплексу."""
    if not (request.user.is_superuser or request.user.is_staff):
        return HttpResponseForbidden('Недостаточно прав.')
    form = StaffSearchForm(request.GET)
    queryset = Staff.objects.filter(is_active=True).select_related(
        'position', 'premises', 'premises__complex'
    )
    if form.is_valid():
        complex_id = form.cleaned_data.get('complex')
        if complex_id:
            queryset = queryset.filter(premises__complex_id=complex_id)
    context = {'staff': queryset, 'form': form}
    return render(request, 'zoo/staff_list.html', context)


@login_required
def staff_my_animals(request):
    """Личный кабинет сотрудника: мои животные и расписание."""
    try:
        staff = request.user.staff_profile
    except Staff.DoesNotExist:
        messages.error(request, 'Вы не зарегистрированы как сотрудник.')
        return redirect('home')
    animals = staff.animals.filter(is_active=True).select_related(
        'species', 'premises'
    ).prefetch_related('feeding_schedules__feed_type')
    feeding = FeedingSchedule.objects.filter(
        animal__caretaker=staff
    ).select_related('animal', 'feed_type').order_by('day_of_week', 'time')
    context = {'staff': staff, 'animals': animals, 'feeding': feeding}
    return render(request, 'zoo/staff_cabinet.html', context)


# ─────────────────────────────────────────────────────────────
# Statistics
# ─────────────────────────────────────────────────────────────

def statistics_view(request):
    """Страница статистики зоопарка."""
    logger.info(f'Statistics page accessed by {request.user}')

    # --- Основная статистика ---
    total_animals = Animal.objects.filter(is_active=True).count()
    total_species = AnimalSpecies.objects.count()
    total_families = AnimalFamily.objects.count()
    total_staff = Staff.objects.filter(is_active=True).count()
    total_premises = Premises.objects.count()

    # Животные по семействам
    animals_by_family = (
        AnimalFamily.objects.annotate(count=Count('species__animals'))
        .filter(count__gt=0)
        .order_by('-count')
    )

    # Животные по комплексам
    animals_by_complex = (
        Complex.objects.annotate(
            count=Count('premises__animals', filter=Q(premises__animals__is_active=True))
        ).filter(count__gt=0).order_by('-count')
    )

    # Суточное потребление корма по комплексам
    feed_by_complex = []
    for c in Complex.objects.all():
        total_feed = (
            Animal.objects.filter(premises__complex=c, is_active=True)
            .aggregate(total=Sum('species__daily_feed_amount'))['total'] or 0
        )
        feed_by_complex.append({'name': c.name, 'total': float(total_feed)})

    # Список животных по алфавиту
    animals_alpha = Animal.objects.filter(is_active=True).select_related(
        'species', 'premises'
    ).order_by('name')

    # Статистика веса (если есть данные)
    weights = list(
        Animal.objects.filter(is_active=True, weight__isnull=False)
        .values_list('weight', flat=True)
    )
    weight_stats = {}
    if weights:
        floats = [float(w) for w in weights]
        weight_stats = {
            'avg': round(mean(floats), 2),
            'median': round(median(floats), 2),
            'min': round(min(floats), 2),
            'max': round(max(floats), 2),
        }

    # Статистика возраста
    ages = [
        date.today().year - a.birth_year
        for a in Animal.objects.filter(is_active=True)
        if a.birth_year
    ]
    age_stats = {}
    if ages:
        age_stats = {
            'avg': round(mean(ages), 1),
            'median': round(median(ages), 1),
            'min': min(ages),
            'max': max(ages),
        }

    # Поступления по годам (для графика)
    from django.db.models.functions import ExtractYear
    admissions_by_year = (
        Animal.objects.filter(is_active=True)
        .annotate(year=ExtractYear('admission_date'))
        .values('year')
        .annotate(count=Count('id'))
        .order_by('year')
    )

    # Количество видов в каждом семействе
    species_by_family = AnimalFamily.objects.annotate(
        count=Count('species')
    ).filter(count__gt=0).order_by('-count')

    # Наиболее представленный вид
    popular_species = (
        AnimalSpecies.objects.annotate(
            count=Count('animals', filter=Q(animals__is_active=True))
        ).filter(count__gt=0).order_by('-count').first()
    )

    # Данные для Chart.js (JSON)
    chart_family = {
        'labels': [a.name for a in animals_by_family],
        'data': [a.count for a in animals_by_family],
    }
    chart_complex = {
        'labels': [a.name for a in animals_by_complex],
        'data': [a.count for a in animals_by_complex],
    }
    chart_admissions = {
        'labels': [str(r['year']) for r in admissions_by_year if r['year']],
        'data': [r['count'] for r in admissions_by_year if r['year']],
    }
    chart_feed = {
        'labels': [x['name'] for x in feed_by_complex],
        'data': [x['total'] for x in feed_by_complex],
    }

    context = {
        'total_animals': total_animals,
        'total_species': total_species,
        'total_families': total_families,
        'total_staff': total_staff,
        'total_premises': total_premises,
        'animals_by_family': animals_by_family,
        'animals_by_complex': animals_by_complex,
        'animals_alpha': animals_alpha,
        'weight_stats': weight_stats,
        'age_stats': age_stats,
        'species_by_family': species_by_family,
        'popular_species': popular_species,
        'feed_by_complex': feed_by_complex,
        # JSON для Chart.js
        'chart_family_json': json.dumps(chart_family, ensure_ascii=False),
        'chart_complex_json': json.dumps(chart_complex, ensure_ascii=False),
        'chart_admissions_json': json.dumps(chart_admissions, ensure_ascii=False),
        'chart_feed_json': json.dumps(chart_feed, ensure_ascii=False),
    }
    return render(request, 'zoo/statistics.html', context)


# ─────────────────────────────────────────────────────────────
# Feeding Schedule CRUD
# ─────────────────────────────────────────────────────────────

@login_required
def feeding_schedule_create(request, animal_pk):
    """Добавить запись расписания кормления."""
    animal = get_object_or_404(Animal, pk=animal_pk)
    if not request.user.is_superuser:
        # Только если этот сотрудник — смотрящий за животным
        try:
            staff = request.user.staff_profile
            if animal.caretaker != staff:
                messages.error(request, 'Вы не являетесь смотрящим этого животного.')
                return redirect('animal_detail', pk=animal_pk)
        except Exception:
            messages.error(request, 'Доступ запрещён.')
            return redirect('animal_detail', pk=animal_pk)

    if request.method == 'POST':
        form = FeedingScheduleForm(request.POST)
        if form.is_valid():
            schedule = form.save()
            messages.success(request, 'Расписание кормления добавлено.')
            return redirect('animal_detail', pk=animal_pk)
    else:
        form = FeedingScheduleForm(initial={'animal': animal})
    return render(request, 'zoo/feeding_form.html', {'form': form, 'animal': animal})


# ─────────────────────────────────────────────────────────────
# Matplotlib chart (генерация графика на стороне сервера)
# ─────────────────────────────────────────────────────────────

def statistics_chart_png(request):
    """
    Генерация графика РАСПРЕДЕЛЕНИЯ ПОКАЗАТЕЛЕЙ через matplotlib
    на стороне сервера. Возвращает готовое изображение PNG.

    Строится распределение животных по семействам (столбчатая диаграмма)
    и динамика поступлений по годам (линейный график) — два подграфика
    на одном рисунке. Картинка отдаётся как image/png и встраивается
    в шаблон статистики через <img>.
    """
    import io
    import matplotlib
    matplotlib.use('Agg')  # неинтерактивный бэкенд для рендера без дисплея
    import matplotlib.pyplot as plt
    from django.http import HttpResponse
    from django.db.models.functions import ExtractYear

    logger.info(f'Matplotlib chart generated for {request.user}')

    # --- Данные: животные по семействам ---
    families = (
        AnimalFamily.objects.annotate(
            count=Count('species__animals', filter=Q(species__animals__is_active=True))
        ).filter(count__gt=0).order_by('-count')
    )
    fam_labels = [f.name for f in families]
    fam_values = [f.count for f in families]

    # --- Данные: поступления по годам ---
    admissions = (
        Animal.objects.filter(is_active=True)
        .annotate(year=ExtractYear('admission_date'))
        .values('year').annotate(count=Count('id')).order_by('year')
    )
    adm_years = [str(r['year']) for r in admissions if r['year']]
    adm_values = [r['count'] for r in admissions if r['year']]

    # --- Рисуем фигуру с двумя подграфиками ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    fig.suptitle('Статистика зоопарка (matplotlib, серверная генерация)', fontsize=13, fontweight='bold')

    # Подграфик 1 — распределение по семействам
    if fam_labels:
        bars = ax1.bar(fam_labels, fam_values, color='#f4a259')
        ax1.set_title('Животные по семействам')
        ax1.set_ylabel('Количество')
        ax1.tick_params(axis='x', rotation=45)
        for b in bars:
            ax1.text(b.get_x() + b.get_width() / 2, b.get_height(),
                     int(b.get_height()), ha='center', va='bottom', fontsize=8)
    else:
        ax1.text(0.5, 0.5, 'Нет данных', ha='center', va='center')

    # Подграфик 2 — динамика поступлений по годам
    if adm_years:
        ax2.plot(adm_years, adm_values, marker='o', color='#2a9d8f', linewidth=2)
        ax2.fill_between(range(len(adm_years)), adm_values, alpha=0.15, color='#2a9d8f')
        ax2.set_title('Поступления животных по годам')
        ax2.set_ylabel('Количество')
        ax2.tick_params(axis='x', rotation=45)
        ax2.grid(True, alpha=0.3)
    else:
        ax2.text(0.5, 0.5, 'Нет данных', ha='center', va='center')

    fig.tight_layout(rect=[0, 0, 1, 0.96])

    # --- Сохраняем в буфер и отдаём как PNG ---
    buffer = io.BytesIO()
    fig.savefig(buffer, format='png', dpi=90)
    plt.close(fig)  # освобождаем память
    buffer.seek(0)
    return HttpResponse(buffer.getvalue(), content_type='image/png')
