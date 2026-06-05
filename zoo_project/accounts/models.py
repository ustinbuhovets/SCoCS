from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError
from datetime import date

phone_regex = RegexValidator(
    regex=r'^\+375 \((29|33|44|25)\) \d{3}-\d{2}-\d{2}$',
    message='Номер телефона должен быть в формате +375 (29) XXX-XX-XX'
)


def validate_adult(value):
    if value is None:
        return
    today = date.today()
    age = today.year - value.year - (
        (today.month, today.day) < (value.month, value.day)
    )
    if age < 18:
        raise ValidationError('Возраст должен быть не менее 18 лет (18+).')


class UserProfile(models.Model):
    """Расширенный профиль пользователя — OneToOne с User"""
    ROLE_CHOICES = [
        ('visitor', 'Посетитель'),
        ('staff_member', 'Сотрудник'),
    ]
    TIMEZONE_CHOICES = [
        ('Europe/Minsk', 'Минск (UTC+3)'),
        ('Europe/Moscow', 'Москва (UTC+3)'),
        ('Europe/Kyiv', 'Киев (UTC+2)'),
        ('Europe/Warsaw', 'Варшава (UTC+1)'),
        ('Europe/London', 'Лондон (UTC+0)'),
        ('UTC', 'UTC'),
    ]

    # OneToOneField
    user = models.OneToOneField(
        User, on_delete=models.CASCADE,
        related_name='profile', verbose_name='Пользователь'
    )
    role = models.CharField(
        max_length=20, choices=ROLE_CHOICES,
        default='visitor', verbose_name='Роль'
    )
    phone = models.CharField(
        max_length=22, blank=True, validators=[phone_regex],
        verbose_name='Телефон',
        help_text='Формат: +375 (29) XXX-XX-XX'
    )
    date_of_birth = models.DateField(
        null=True, blank=True,
        verbose_name='Дата рождения',
        validators=[validate_adult]
    )
    avatar = models.ImageField(
        upload_to='avatars/', blank=True, null=True,
        verbose_name='Аватар'
    )
    timezone = models.CharField(
        max_length=50, choices=TIMEZONE_CHOICES,
        default='Europe/Minsk', verbose_name='Часовой пояс'
    )
    bio = models.TextField(blank=True, verbose_name='О себе')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Профиль пользователя'
        verbose_name_plural = 'Профили пользователей'

    def __str__(self):
        return f'Профиль: {self.user.username} ({self.get_role_display()})'

    @property
    def is_staff_member(self):
        return self.role == 'staff_member' or hasattr(self.user, 'staff_profile')

    @property
    def is_visitor(self):
        return self.role == 'visitor'

    @property
    def age(self):
        if not self.date_of_birth:
            return None
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )

    def clean(self):
        super().clean()
        if self.date_of_birth:
            validate_adult(self.date_of_birth)
