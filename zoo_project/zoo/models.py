import re
from datetime import date
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError


# ─────────────────────────────────────────────────────────────
# Validators — СЕРВЕРНАЯ ВАЛИДАЦИЯ (на уровне моделей/БД)
# ─────────────────────────────────────────────────────────────

# СЕРВЕРНАЯ ВАЛИДАЦИЯ: телефон в формате +375 (29) XXX-XX-XX
phone_regex = RegexValidator(
    regex=r'^\+375 \((29|33|44|25)\) \d{3}-\d{2}-\d{2}$',
    message='Номер телефона должен быть в формате +375 (29) XXX-XX-XX'
)


def validate_adult(value):
    """СЕРВЕРНАЯ ВАЛИДАЦИЯ: возраст 18+ (проверка через datetime)."""
    if value is None:
        return
    today = date.today()
    age = today.year - value.year - (
        (today.month, today.day) < (value.month, value.day)
    )
    if age < 18:
        raise ValidationError('Возраст должен быть не менее 18 лет (18+).')


# ─────────────────────────────────────────────────────────────
# Reference tables
# ─────────────────────────────────────────────────────────────

class AnimalFamily(models.Model):
    """Семейство/Класс животного"""
    name = models.CharField(max_length=100, unique=True, verbose_name='Семейство')
    description = models.TextField(blank=True, verbose_name='Описание')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Семейство животного'
        verbose_name_plural = 'Семейства животных'
        ordering = ['name']

    def __str__(self):
        return self.name


class AnimalSpecies(models.Model):
    """Вид животного"""
    CONTINENT_CHOICES = [
        ('africa', 'Африка'),
        ('asia', 'Азия'),
        ('europe', 'Европа'),
        ('north_america', 'Северная Америка'),
        ('south_america', 'Южная Америка'),
        ('australia', 'Австралия и Океания'),
        ('antarctica', 'Антарктида'),
    ]
    CONSERVATION_CHOICES = [
        ('EX', 'Вымерший (EX)'),
        ('CR', 'На грани исчезновения (CR)'),
        ('EN', 'Исчезающий (EN)'),
        ('VU', 'Уязвимый (VU)'),
        ('NT', 'Близкий к уязвимому (NT)'),
        ('LC', 'Вызывающий наименьшие опасения (LC)'),
    ]

    name = models.CharField(max_length=100, verbose_name='Вид')
    latin_name = models.CharField(max_length=150, blank=True, verbose_name='Латинское название')
    family = models.ForeignKey(
        AnimalFamily, on_delete=models.CASCADE,
        verbose_name='Семейство', related_name='species'
    )
    daily_feed_amount = models.DecimalField(
        max_digits=8, decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='Суточное потребление корма (кг)'
    )
    continent = models.CharField(
        max_length=20, choices=CONTINENT_CHOICES,
        verbose_name='Континент обитания'
    )
    conservation_status = models.CharField(
        max_length=2, choices=CONSERVATION_CHOICES,
        blank=True, verbose_name='Охранный статус (МСОП)'
    )
    description = models.TextField(blank=True, verbose_name='Описание вида')
    wikipedia_title = models.CharField(
        max_length=200, blank=True,
        verbose_name='Название на Wikipedia (EN)',
        help_text='Используется для загрузки справки через Wikipedia API'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Вид животного'
        verbose_name_plural = 'Виды животных'
        ordering = ['name']

    def __str__(self):
        return self.name


class FeedType(models.Model):
    """Вид корма"""
    name = models.CharField(max_length=100, unique=True, verbose_name='Название корма')
    description = models.TextField(blank=True, verbose_name='Описание')
    unit = models.CharField(max_length=20, default='кг', verbose_name='Единица измерения')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Вид корма'
        verbose_name_plural = 'Виды корма'
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.unit})'


class Country(models.Model):
    """Страна обитания"""
    name = models.CharField(max_length=100, unique=True, verbose_name='Название страны')
    code = models.CharField(max_length=3, blank=True, verbose_name='Код страны (ISO)')

    class Meta:
        verbose_name = 'Страна обитания'
        verbose_name_plural = 'Страны обитания'
        ordering = ['name']

    def __str__(self):
        return self.name


# ─────────────────────────────────────────────────────────────
# Complex / Premises
# ─────────────────────────────────────────────────────────────

class Complex(models.Model):
    """Комплекс / Зона зоопарка"""
    name = models.CharField(max_length=100, unique=True, verbose_name='Название комплекса')
    description = models.TextField(blank=True, verbose_name='Описание')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Комплекс'
        verbose_name_plural = 'Комплексы'
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def total_animals(self):
        return Animal.objects.filter(
            premises__complex=self, is_active=True
        ).count()

    @property
    def daily_feed_total(self):
        from django.db.models import Sum, F
        result = Animal.objects.filter(
            premises__complex=self, is_active=True
        ).aggregate(total=Sum('species__daily_feed_amount'))
        return result['total'] or 0


class Premises(models.Model):
    """Помещение"""
    number = models.PositiveSmallIntegerField(
        unique=True,
        validators=[MinValueValidator(1), MaxValueValidator(999)],
        verbose_name='Номер помещения'
    )
    name = models.CharField(max_length=150, verbose_name='Название')
    complex = models.ForeignKey(
        Complex, on_delete=models.CASCADE,
        verbose_name='Комплекс', related_name='premises'
    )
    has_water = models.BooleanField(default=False, verbose_name='Наличие водоёма')
    has_heating = models.BooleanField(default=True, verbose_name='Наличие отопления')
    area = models.DecimalField(
        max_digits=10, decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='Площадь (м²)'
    )
    capacity = models.PositiveIntegerField(default=10, verbose_name='Вместимость (животных)')
    description = models.TextField(blank=True, verbose_name='Описание')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Помещение'
        verbose_name_plural = 'Помещения'
        ordering = ['number']

    def __str__(self):
        return f'№{self.number} — {self.name} ({self.complex.name})'

    @property
    def animal_count(self):
        return self.animals.filter(is_active=True).count()

    @property
    def is_full(self):
        return self.animal_count >= self.capacity


# ─────────────────────────────────────────────────────────────
# Staff
# ─────────────────────────────────────────────────────────────

class Position(models.Model):
    """Должность сотрудника"""
    name = models.CharField(max_length=100, unique=True, verbose_name='Должность')
    description = models.TextField(blank=True, verbose_name='Описание')
    salary = models.DecimalField(
        max_digits=10, decimal_places=2,
        null=True, blank=True,
        verbose_name='Базовый оклад (BYN)'
    )

    class Meta:
        verbose_name = 'Должность'
        verbose_name_plural = 'Должности'
        ordering = ['name']

    def __str__(self):
        return self.name


class Staff(models.Model):
    """Сотрудник зоопарка — OneToOne с User"""
    # OneToOneField (один к одному)
    user = models.OneToOneField(
        User, on_delete=models.CASCADE,
        related_name='staff_profile',
        verbose_name='Пользователь'
    )
    first_name = models.CharField(max_length=100, verbose_name='Имя')
    last_name = models.CharField(max_length=100, verbose_name='Фамилия')
    middle_name = models.CharField(max_length=100, blank=True, verbose_name='Отчество')
    # ForeignKey (один ко многим)
    position = models.ForeignKey(
        Position, on_delete=models.SET_NULL,
        null=True, verbose_name='Должность', related_name='staff'
    )
    premises = models.ForeignKey(
        Premises, on_delete=models.SET_NULL,
        null=True, blank=True,
        verbose_name='Рабочее помещение', related_name='staff'
    )
    phone = models.CharField(
        max_length=22, validators=[phone_regex],
        verbose_name='Телефон',
        help_text='Формат: +375 (29) XXX-XX-XX'
    )
    email = models.EmailField(verbose_name='Email')
    photo = models.ImageField(
        upload_to='staff/', blank=True, null=True,
        verbose_name='Фото'
    )
    date_of_birth = models.DateField(
        verbose_name='Дата рождения',
        validators=[validate_adult]
    )
    hire_date = models.DateField(default=date.today, verbose_name='Дата найма')
    is_active = models.BooleanField(default=True, verbose_name='Работает')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Сотрудник'
        verbose_name_plural = 'Сотрудники'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return self.full_name

    @property
    def full_name(self):
        parts = [self.last_name, self.first_name, self.middle_name]
        return ' '.join(p for p in parts if p).strip()

    @property
    def age(self):
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )

    def clean(self):
        super().clean()
        if self.date_of_birth:
            validate_adult(self.date_of_birth)


# ─────────────────────────────────────────────────────────────
# Animal
# ─────────────────────────────────────────────────────────────

class Animal(models.Model):
    """Животное"""
    GENDER_CHOICES = [
        ('M', 'Самец'),
        ('F', 'Самка'),
        ('U', 'Неизвестно'),
    ]

    name = models.CharField(max_length=100, verbose_name='Имя/Кличка')
    species = models.ForeignKey(
        AnimalSpecies, on_delete=models.CASCADE,
        verbose_name='Вид', related_name='animals'
    )
    # ForeignKey (один ко многим)
    premises = models.ForeignKey(
        Premises, on_delete=models.CASCADE,
        verbose_name='Помещение', related_name='animals'
    )
    caretaker = models.ForeignKey(
        Staff, on_delete=models.SET_NULL,
        null=True, blank=True,
        verbose_name='Смотрящий сотрудник', related_name='animals'
    )
    admission_date = models.DateField(verbose_name='Дата поступления в зоопарк')
    birth_year = models.PositiveIntegerField(
        verbose_name='Год рождения',
        validators=[MinValueValidator(1900), MaxValueValidator(2100)]
    )
    gender = models.CharField(
        max_length=1, choices=GENDER_CHOICES,
        default='U', verbose_name='Пол'
    )
    photo = models.ImageField(
        upload_to='animals/', blank=True, null=True,
        verbose_name='Фото'
    )
    description = models.TextField(verbose_name='Описание')
    facts = models.TextField(blank=True, verbose_name='Интересные факты')
    weight = models.DecimalField(
        max_digits=8, decimal_places=2,
        null=True, blank=True,
        validators=[MinValueValidator(0)],
        verbose_name='Вес (кг)'
    )
    height = models.DecimalField(
        max_digits=6, decimal_places=2,
        null=True, blank=True,
        validators=[MinValueValidator(0)],
        verbose_name='Рост/Длина (м)'
    )
    # ManyToManyField (многие ко многим)
    habitat_countries = models.ManyToManyField(
        Country, blank=True,
        verbose_name='Страны естественного обитания',
        related_name='animals'
    )
    feed_types = models.ManyToManyField(
        FeedType, blank=True,
        verbose_name='Виды корма', related_name='animals'
    )
    is_active = models.BooleanField(default=True, verbose_name='Находится в зоопарке')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Животное'
        verbose_name_plural = 'Животные'
        ordering = ['name']
        indexes = [
            models.Index(fields=['species']),
            models.Index(fields=['premises']),
            models.Index(fields=['admission_date']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f'{self.name} ({self.species.name})'

    @property
    def is_recent(self):
        """Поступило в зоопарк в последние 6 месяцев."""
        from datetime import timedelta
        six_months_ago = date.today() - timedelta(days=180)
        return self.admission_date >= six_months_ago

    @property
    def age_estimate(self):
        """Примерный возраст в годах."""
        return date.today().year - self.birth_year

    @property
    def photo_url(self):
        if self.photo:
            return self.photo.url
        return '/static/images/animal_placeholder.svg'


class FeedingSchedule(models.Model):
    """Расписание кормления"""
    DAYS_CHOICES = [
        (0, 'Понедельник'),
        (1, 'Вторник'),
        (2, 'Среда'),
        (3, 'Четверг'),
        (4, 'Пятница'),
        (5, 'Суббота'),
        (6, 'Воскресенье'),
    ]

    animal = models.ForeignKey(
        Animal, on_delete=models.CASCADE,
        verbose_name='Животное', related_name='feeding_schedules'
    )
    feed_type = models.ForeignKey(
        FeedType, on_delete=models.CASCADE,
        verbose_name='Вид корма'
    )
    day_of_week = models.IntegerField(
        choices=DAYS_CHOICES, verbose_name='День недели'
    )
    time = models.TimeField(verbose_name='Время кормления')
    amount = models.DecimalField(
        max_digits=6, decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='Количество (кг/ед.)'
    )
    notes = models.TextField(blank=True, verbose_name='Примечания')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Расписание кормления'
        verbose_name_plural = 'Расписания кормления'
        ordering = ['day_of_week', 'time']
        unique_together = ('animal', 'day_of_week', 'time', 'feed_type')

    def __str__(self):
        return f'{self.animal.name} — {self.get_day_of_week_display()} {self.time.strftime("%H:%M")}'
