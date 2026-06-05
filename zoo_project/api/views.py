import json
import logging
import requests
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_GET
from django.conf import settings
from django.db.models import Count, Sum, Q

from zoo.models import Animal, AnimalFamily, Complex, Premises

logger = logging.getLogger('api')


def _require_auth(view_func):
    """Декоратор: API недоступно для неавторизованных пользователей."""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            logger.warning(f'Unauthorized API access attempt: {request.path}')
            return JsonResponse(
                {'error': 'Требуется авторизация. Пожалуйста, войдите в систему.'},
                status=401
            )
        return view_func(request, *args, **kwargs)
    wrapper.__name__ = view_func.__name__
    return wrapper


@require_GET
@_require_auth
def api_animals(request):
    """GET /api/animals/ — список животных (JSON)."""
    logger.info(f'API animals list by {request.user.username}')
    q = request.GET.get('q', '')
    family = request.GET.get('family', '')
    animals = Animal.objects.filter(is_active=True).select_related(
        'species', 'species__family', 'premises'
    )
    if q:
        animals = animals.filter(
            Q(name__icontains=q) | Q(species__name__icontains=q)
        )
    if family:
        animals = animals.filter(species__family__name__icontains=family)
    data = [
        {
            'id': a.pk,
            'name': a.name,
            'species': a.species.name,
            'family': a.species.family.name,
            'premises': a.premises.name,
            'admission_date': a.admission_date.strftime('%d/%m/%Y'),
            'is_recent': a.is_recent,
            'photo_url': request.build_absolute_uri(a.photo.url) if a.photo else None,
        }
        for a in animals[:50]
    ]
    return JsonResponse({'count': len(data), 'results': data})


@require_GET
@_require_auth
def api_animal_detail(request, pk):
    """GET /api/animals/<pk>/ — детали животного (JSON)."""
    try:
        animal = Animal.objects.select_related(
            'species', 'species__family', 'premises', 'caretaker'
        ).prefetch_related('habitat_countries', 'feed_types').get(pk=pk)
    except Animal.DoesNotExist:
        return JsonResponse({'error': 'Животное не найдено.'}, status=404)
    data = {
        'id': animal.pk,
        'name': animal.name,
        'species': animal.species.name,
        'latin_name': animal.species.latin_name,
        'family': animal.species.family.name,
        'continent': animal.species.get_continent_display(),
        'premises': str(animal.premises),
        'complex': animal.premises.complex.name,
        'caretaker': animal.caretaker.full_name if animal.caretaker else None,
        'admission_date': animal.admission_date.strftime('%d/%m/%Y'),
        'birth_year': animal.birth_year,
        'gender': animal.get_gender_display(),
        'weight': float(animal.weight) if animal.weight else None,
        'height': float(animal.height) if animal.height else None,
        'description': animal.description,
        'facts': animal.facts,
        'countries': [c.name for c in animal.habitat_countries.all()],
        'feed_types': [f.name for f in animal.feed_types.all()],
        'is_recent': animal.is_recent,
        'daily_feed_kg': float(animal.species.daily_feed_amount),
    }
    return JsonResponse(data)


@require_GET
@_require_auth
def api_statistics(request):
    """GET /api/statistics/ — статистика зоопарка (JSON)."""
    from zoo.models import AnimalSpecies, Staff, FeedingSchedule
    stats = {
        'total_animals': Animal.objects.filter(is_active=True).count(),
        'total_species': AnimalSpecies.objects.count(),
        'total_families': AnimalFamily.objects.count(),
        'total_staff': Staff.objects.filter(is_active=True).count(),
        'total_premises': Premises.objects.count(),
        'animals_by_complex': [
            {'name': c.name, 'count': c.total_animals}
            for c in Complex.objects.all()
            if c.total_animals > 0
        ],
        'animals_by_family': [
            {
                'family': f.name,
                'count': Animal.objects.filter(
                    species__family=f, is_active=True
                ).count()
            }
            for f in AnimalFamily.objects.all()
        ],
    }
    return JsonResponse(stats)


@require_GET
@_require_auth
def api_weather(request):
    """GET /api/weather/ — погода в зоопарке через Open-Meteo."""
    try:
        url = (
            f'https://api.open-meteo.com/v1/forecast'
            f'?latitude={settings.ZOO_LATITUDE}'
            f'&longitude={settings.ZOO_LONGITUDE}'
            f'&current=temperature_2m,weather_code,wind_speed_10m,relative_humidity_2m'
            f'&timezone={settings.ZOO_TIMEZONE}'
        )
        resp = requests.get(url, timeout=5)
        if resp.status_code == 200:
            return JsonResponse(resp.json())
        return JsonResponse({'error': 'Не удалось получить данные погоды.'}, status=502)
    except Exception as e:
        logger.error(f'Weather API error: {e}')
        return JsonResponse({'error': str(e)}, status=500)


@require_GET
@_require_auth
def api_wikipedia(request):
    """GET /api/wikipedia/?title=... — справка из Wikipedia."""
    title = request.GET.get('title', '').strip()
    if not title:
        return JsonResponse({'error': 'Параметр title обязателен.'}, status=400)
    try:
        url = f'https://en.wikipedia.org/api/rest_v1/page/summary/{title.replace(" ", "_")}'
        resp = requests.get(url, timeout=5, headers={'User-Agent': 'ZooProject/1.0'})
        if resp.status_code == 200:
            data = resp.json()
            return JsonResponse({
                'title': data.get('title', ''),
                'extract': data.get('extract', ''),
                'url': data.get('content_urls', {}).get('desktop', {}).get('page', ''),
                'thumbnail': data.get('thumbnail', {}).get('source', ''),
            })
        return JsonResponse({'error': 'Статья не найдена.'}, status=404)
    except Exception as e:
        logger.error(f'Wikipedia API error: {e}')
        return JsonResponse({'error': str(e)}, status=500)
