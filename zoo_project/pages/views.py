import logging
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from .models import (
    Article, CompanyInfo, CompanyHistory, Term,
    Contact, Vacancy, Review, PromoCode, TicketType, Ticket
)
from .forms import ReviewForm, TicketBuyForm, PromoCheckForm, TicketEditForm

logger = logging.getLogger('pages')


def home_redirect(request):
    return redirect('home')


def about(request):
    """О компании."""
    company = CompanyInfo.objects.first()
    history = CompanyHistory.objects.filter(company=company).order_by('year') if company else []
    return render(request, 'pages/about.html', {
        'company': company,
        'history': history,
    })


def news_list(request):
    """Новости — список статей."""
    articles = Article.objects.filter(is_published=True).order_by('-published_date')
    return render(request, 'pages/news_list.html', {'articles': articles})


def news_detail(request, pk):
    """Детальная страница статьи."""
    article = get_object_or_404(Article, pk=pk, is_published=True)
    related = Article.objects.filter(is_published=True).exclude(pk=pk)[:3]
    return render(request, 'pages/news_detail.html', {
        'article': article,
        'related': related,
    })


def glossary(request):
    """Словарь терминов / FAQ."""
    q = request.GET.get('q', '').strip()
    terms = Term.objects.all().order_by('order', 'date_added')
    if q:
        terms = terms.filter(question__icontains=q)
    return render(request, 'pages/glossary.html', {'terms': terms, 'q': q})


def contacts(request):
    """Контакты."""
    contacts_list = Contact.objects.all().order_by('order')
    company = CompanyInfo.objects.first()
    return render(request, 'pages/contacts.html', {
        'contacts': contacts_list,
        'company': company,
    })


def privacy(request):
    """Политика конфиденциальности."""
    return render(request, 'pages/privacy.html')


def vacancies(request):
    """Вакансии."""
    active = Vacancy.objects.filter(is_active=True).order_by('-created_at')
    archived = Vacancy.objects.filter(is_active=False).order_by('-created_at')
    return render(request, 'pages/vacancies.html', {
        'active_vacancies': active,
        'archived_vacancies': archived,
    })


def reviews(request):
    """Отзывы + форма добавления."""
    reviews_list = Review.objects.filter(is_approved=True).order_by('-date').select_related('user')
    form = None
    if request.user.is_authenticated:
        if request.method == 'POST':
            form = ReviewForm(request.POST)
            if form.is_valid():
                review = form.save(commit=False)
                review.user = request.user
                review.save()
                logger.info(f'New review by {request.user.username}')
                messages.success(request, 'Спасибо за ваш отзыв!')
                return redirect('reviews')
            else:
                messages.error(request, 'Пожалуйста, исправьте ошибки.')
        else:
            form = ReviewForm()
    avg_rating = None
    if reviews_list.count() > 0:
        total = sum(r.rating for r in reviews_list)
        avg_rating = round(total / reviews_list.count(), 1)
    return render(request, 'pages/reviews.html', {
        'reviews': reviews_list,
        'form': form,
        'avg_rating': avg_rating,
    })


def promo(request):
    """Промокоды и купоны."""
    from datetime import date
    today = date.today()
    active_promos = PromoCode.objects.filter(
        is_active=True, valid_until__gte=today
    ).order_by('valid_until')
    archived_promos = PromoCode.objects.filter(
        valid_until__lt=today
    ).order_by('-valid_until')

    check_form = PromoCheckForm(request.GET or None)
    promo_result = None
    if check_form.is_valid():
        code = check_form.cleaned_data.get('code', '').strip().upper()
        try:
            promo_obj = PromoCode.objects.get(code__iexact=code)
            promo_result = {
                'found': True,
                'valid': promo_obj.is_valid_now,
                'promo': promo_obj,
            }
        except PromoCode.DoesNotExist:
            promo_result = {'found': False}

    return render(request, 'pages/promo.html', {
        'active_promos': active_promos,
        'archived_promos': archived_promos,
        'check_form': check_form,
        'promo_result': promo_result,
    })


@login_required
def buy_ticket(request):
    """Купить билет."""
    if request.method == 'POST':
        form = TicketBuyForm(request.POST)
        if form.is_valid():
            ticket_type = form.cleaned_data['ticket_type']
            visit_date = form.cleaned_data['visit_date']
            quantity = form.cleaned_data['quantity']
            promo_code = form.cleaned_data.get('promo_code')

            unit_price = ticket_type.get_price_for_date(visit_date)
            ticket = Ticket.objects.create(
                user=request.user,
                ticket_type=ticket_type,
                visit_date=visit_date,
                quantity=quantity,
                unit_price=unit_price,
                promo_code=promo_code,
                total_price=0,  # пересчитается в save()
            )
            if promo_code:
                promo_code.times_used += 1
                promo_code.save(update_fields=['times_used'])

            logger.info(f'Ticket purchased: #{ticket.pk} by {request.user.username}')
            messages.success(
                request,
                f'Билет успешно куплен! Посещение: {visit_date.strftime("%d/%m/%Y")}. '
                f'Итого: {ticket.total_price} BYN'
            )
            return redirect('my_tickets')
        else:
            messages.error(request, 'Исправьте ошибки в форме.')
    else:
        form = TicketBuyForm()

    ticket_types = TicketType.objects.filter(is_active=True)
    return render(request, 'pages/buy_ticket.html', {
        'form': form,
        'ticket_types': ticket_types,
    })


@login_required
def my_tickets(request):
    """Личный кабинет посетителя: мои билеты."""
    tickets = Ticket.objects.filter(user=request.user).select_related(
        'ticket_type', 'promo_code'
    ).order_by('-purchase_date')
    return render(request, 'pages/my_tickets.html', {'tickets': tickets})


@login_required
def ticket_update(request, pk):
    """Редактирование билета пользователем (U в CRUD).

    Пользователь может изменить только СВОЙ билет (проверка владельца).
    """
    ticket = get_object_or_404(Ticket, pk=pk)
    # Разграничение прав: редактировать можно только свой билет
    if ticket.user != request.user:
        messages.error(request, 'Вы можете редактировать только свои билеты.')
        return redirect('my_tickets')
    if ticket.status in ('used', 'cancelled'):
        messages.error(request, 'Использованный или отменённый билет нельзя изменить.')
        return redirect('my_tickets')

    if request.method == 'POST':
        form = TicketEditForm(request.POST)
        if form.is_valid():
            ticket.visit_date = form.cleaned_data['visit_date']
            ticket.quantity = form.cleaned_data['quantity']
            # пересчёт цены: unit_price зависит от дня недели
            ticket.unit_price = ticket.ticket_type.get_price_for_date(ticket.visit_date)
            ticket.save()  # total_price пересчитается в Ticket.save()
            logger.info(f'Ticket #{ticket.pk} updated by {request.user.username}')
            messages.success(request, f'Билет #{ticket.pk} обновлён. Новая сумма: {ticket.total_price} BYN')
            return redirect('my_tickets')
        else:
            messages.error(request, 'Исправьте ошибки в форме.')
    else:
        form = TicketEditForm(initial={
            'visit_date': ticket.visit_date,
            'quantity': ticket.quantity,
        })
    return render(request, 'pages/ticket_edit.html', {'form': form, 'ticket': ticket})


@login_required
def ticket_cancel(request, pk):
    """Отмена/удаление билета пользователем (D в CRUD).

    Удалить можно только СВОЙ билет (проверка владельца).
    """
    ticket = get_object_or_404(Ticket, pk=pk)
    # Разграничение прав: удалять можно только свой билет
    if ticket.user != request.user:
        messages.error(request, 'Вы можете отменять только свои билеты.')
        return redirect('my_tickets')

    if request.method == 'POST':
        # вернём счётчик использования промокода, если был
        if ticket.promo_code and ticket.promo_code.times_used > 0:
            ticket.promo_code.times_used -= 1
            ticket.promo_code.save(update_fields=['times_used'])
        num = ticket.pk
        ticket.delete()
        logger.warning(f'Ticket #{num} cancelled (deleted) by {request.user.username}')
        messages.success(request, f'Билет #{num} отменён.')
        return redirect('my_tickets')
    return render(request, 'pages/ticket_confirm_cancel.html', {'ticket': ticket})
