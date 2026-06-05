import logging
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from .forms import CustomUserCreationForm, CustomLoginForm, ProfileEditForm
from .models import UserProfile

logger = logging.getLogger('accounts')


def register(request):
    """Регистрация нового пользователя."""
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            logger.info(f'New user registered: {user.username}')
            messages.success(request, f'Добро пожаловать, {user.first_name or user.username}!')
            return redirect('home')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме.')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})


def user_login(request):
    """Вход в систему."""
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = CustomLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            logger.info(f'User logged in: {user.username}')
            next_url = request.GET.get('next', 'home')
            messages.success(request, f'Вы вошли как {user.username}.')
            return redirect(next_url)
        else:
            messages.error(request, 'Неверный логин или пароль.')
    else:
        form = CustomLoginForm(request)
    return render(request, 'accounts/login.html', {'form': form})


def user_logout(request):
    """Выход из системы."""
    username = request.user.username
    logout(request)
    logger.info(f'User logged out: {username}')
    messages.info(request, 'Вы вышли из системы.')
    return redirect('home')


@login_required
def profile(request):
    """Профиль пользователя."""
    try:
        user_profile = request.user.profile
    except UserProfile.DoesNotExist:
        user_profile = UserProfile.objects.create(user=request.user)

    # Определяем роль для отображения нужного блока
    is_staff_member = hasattr(request.user, 'staff_profile')
    from pages.models import Ticket
    tickets = Ticket.objects.filter(
        user=request.user
    ).select_related('ticket_type').order_by('-purchase_date')[:5]

    context = {
        'user_profile': user_profile,
        'is_staff_member': is_staff_member,
        'recent_tickets': tickets,
        'now': timezone.now(),
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def profile_edit(request):
    """Редактирование профиля."""
    try:
        user_profile = request.user.profile
    except UserProfile.DoesNotExist:
        user_profile = UserProfile.objects.create(user=request.user)

    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=user_profile)
        if form.is_valid():
            # Обновляем User
            request.user.first_name = form.cleaned_data.get('first_name', '')
            request.user.last_name = form.cleaned_data.get('last_name', '')
            request.user.email = form.cleaned_data.get('email', '')
            request.user.save()
            form.save()
            logger.info(f'Profile updated: {request.user.username}')
            messages.success(request, 'Профиль обновлён!')
            return redirect('profile')
        else:
            messages.error(request, 'Исправьте ошибки в форме.')
    else:
        form = ProfileEditForm(
            instance=user_profile,
            initial={
                'first_name': request.user.first_name,
                'last_name': request.user.last_name,
                'email': request.user.email,
            }
        )
    return render(request, 'accounts/profile_edit.html', {'form': form})
