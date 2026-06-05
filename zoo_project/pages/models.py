from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Article(models.Model):
    """Новостная статья"""
    title = models.CharField(max_length=250, verbose_name='Заголовок')
    summary = models.CharField(
        max_length=500, verbose_name='Краткое содержание',
        help_text='Одно предложение для превью'
    )
    content = models.TextField(verbose_name='Полный текст')
    image = models.ImageField(
        upload_to='articles/', blank=True, null=True,
        verbose_name='Изображение'
    )
    is_published = models.BooleanField(default=True, verbose_name='Опубликовано')
    published_date = models.DateTimeField(default=timezone.now, verbose_name='Дата публикации')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Статья'
        verbose_name_plural = 'Статьи'
        ordering = ['-published_date']

    def __str__(self):
        return self.title


class CompanyInfo(models.Model):
    """Информация о компании (таблица с одной записью)"""
    title = models.CharField(max_length=200, verbose_name='Название организации')
    text = models.TextField(verbose_name='Описание компании')
    video_url = models.URLField(blank=True, verbose_name='Ссылка на видео')
    logo = models.ImageField(
        upload_to='company/', blank=True, null=True,
        verbose_name='Логотип'
    )
    requisites = models.TextField(blank=True, verbose_name='Реквизиты')
    founded_year = models.PositiveIntegerField(
        null=True, blank=True, verbose_name='Год основания'
    )
    address = models.CharField(max_length=300, blank=True, verbose_name='Адрес')
    phone = models.CharField(max_length=22, blank=True, verbose_name='Телефон')
    email = models.EmailField(blank=True, verbose_name='Email')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Информация о компании'
        verbose_name_plural = 'Информация о компании'

    def __str__(self):
        return self.title


class CompanyHistory(models.Model):
    """История компании по годам"""
    company = models.ForeignKey(
        CompanyInfo, on_delete=models.CASCADE,
        related_name='history', verbose_name='Компания'
    )
    year = models.PositiveIntegerField(verbose_name='Год')
    event = models.TextField(verbose_name='Событие')

    class Meta:
        verbose_name = 'Запись истории'
        verbose_name_plural = 'История компании'
        ordering = ['year']

    def __str__(self):
        return f'{self.year}: {self.event[:50]}'


class Term(models.Model):
    """Словарь терминов и понятий (FAQ)"""
    question = models.CharField(max_length=300, verbose_name='Вопрос/Термин')
    answer = models.TextField(verbose_name='Ответ/Определение')
    date_added = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    updated_at = models.DateTimeField(auto_now=True)
    order = models.PositiveIntegerField(default=0, verbose_name='Порядок')

    class Meta:
        verbose_name = 'Термин/FAQ'
        verbose_name_plural = 'Словарь терминов (FAQ)'
        ordering = ['order', 'date_added']

    def __str__(self):
        return self.question[:80]


class Contact(models.Model):
    """Контактная информация сотрудника"""
    name = models.CharField(max_length=150, verbose_name='ФИО')
    position = models.CharField(max_length=150, verbose_name='Должность')
    phone = models.CharField(max_length=22, blank=True, verbose_name='Телефон')
    email = models.EmailField(blank=True, verbose_name='Email')
    photo = models.ImageField(
        upload_to='contacts/', blank=True, null=True,
        verbose_name='Фото'
    )
    description = models.TextField(blank=True, verbose_name='Описание')
    order = models.PositiveIntegerField(default=0, verbose_name='Порядок')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Контакт'
        verbose_name_plural = 'Контакты'
        ordering = ['order', 'name']

    def __str__(self):
        return f'{self.name} ({self.position})'


class Vacancy(models.Model):
    """Вакансия"""
    title = models.CharField(max_length=200, verbose_name='Название вакансии')
    description = models.TextField(verbose_name='Описание')
    requirements = models.TextField(blank=True, verbose_name='Требования')
    salary_from = models.DecimalField(
        max_digits=10, decimal_places=2,
        null=True, blank=True, verbose_name='Зарплата от (BYN)'
    )
    salary_to = models.DecimalField(
        max_digits=10, decimal_places=2,
        null=True, blank=True, verbose_name='Зарплата до (BYN)'
    )
    is_active = models.BooleanField(default=True, verbose_name='Активна')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Вакансия'
        verbose_name_plural = 'Вакансии'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def salary_display(self):
        if self.salary_from and self.salary_to:
            return f'{self.salary_from}–{self.salary_to} BYN'
        if self.salary_from:
            return f'от {self.salary_from} BYN'
        if self.salary_to:
            return f'до {self.salary_to} BYN'
        return 'Договорная'


RATING_CHOICES = [(i, '★' * i) for i in range(1, 6)]


class Review(models.Model):
    """Отзыв посетителя"""
    user = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name='reviews', verbose_name='Пользователь'
    )
    name = models.CharField(max_length=100, verbose_name='Имя')
    rating = models.IntegerField(
        choices=RATING_CHOICES,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='Оценка'
    )
    text = models.TextField(verbose_name='Текст отзыва')
    date = models.DateTimeField(auto_now_add=True, verbose_name='Дата')
    is_approved = models.BooleanField(default=True, verbose_name='Одобрен')

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-date']

    def __str__(self):
        return f'{self.name} — {self.rating}★ ({self.date.strftime("%d/%m/%Y")})'

    @property
    def stars_range(self):
        return range(self.rating)

    @property
    def empty_stars_range(self):
        return range(5 - self.rating)


class PromoCode(models.Model):
    """Промокод/Купон"""
    code = models.CharField(max_length=50, unique=True, verbose_name='Код')
    discount_percent = models.DecimalField(
        max_digits=5, decimal_places=2,
        validators=[MinValueValidator(1), MaxValueValidator(100)],
        verbose_name='Скидка (%)'
    )
    description = models.TextField(blank=True, verbose_name='Описание')
    valid_from = models.DateField(verbose_name='Действует с')
    valid_until = models.DateField(verbose_name='Действует до')
    is_active = models.BooleanField(default=True, verbose_name='Активен')
    usage_limit = models.PositiveIntegerField(
        null=True, blank=True, verbose_name='Лимит использований'
    )
    times_used = models.PositiveIntegerField(default=0, verbose_name='Использований')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Промокод'
        verbose_name_plural = 'Промокоды'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.code} ({self.discount_percent}%)'

    @property
    def is_valid_now(self):
        from datetime import date
        today = date.today()
        if not self.is_active:
            return False
        if today < self.valid_from or today > self.valid_until:
            return False
        if self.usage_limit and self.times_used >= self.usage_limit:
            return False
        return True

    @property
    def is_archived(self):
        from datetime import date
        return self.valid_until < date.today()


class TicketType(models.Model):
    """Тип билета"""
    WEEKDAY_PRICES_HELP = 'Цена в будний день'

    name = models.CharField(max_length=100, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Описание')
    price_weekday = models.DecimalField(
        max_digits=8, decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='Цена (будни), BYN'
    )
    price_weekend = models.DecimalField(
        max_digits=8, decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='Цена (выходные), BYN'
    )
    is_active = models.BooleanField(default=True, verbose_name='Доступен')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Тип билета'
        verbose_name_plural = 'Типы билетов'
        ordering = ['price_weekday']

    def __str__(self):
        return f'{self.name} (от {self.price_weekday} BYN)'

    def get_price_for_date(self, target_date):
        """Цена зависит от дня недели."""
        if target_date.weekday() >= 5:  # Выходные
            return self.price_weekend
        return self.price_weekday


class Ticket(models.Model):
    """Купленный билет"""
    STATUS_CHOICES = [
        ('pending', 'Ожидает оплаты'),
        ('paid', 'Оплачен'),
        ('used', 'Использован'),
        ('cancelled', 'Отменён'),
    ]

    user = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name='tickets', verbose_name='Пользователь'
    )
    ticket_type = models.ForeignKey(
        TicketType, on_delete=models.CASCADE,
        verbose_name='Тип билета'
    )
    promo_code = models.ForeignKey(
        PromoCode, on_delete=models.SET_NULL,
        null=True, blank=True, verbose_name='Промокод'
    )
    visit_date = models.DateField(verbose_name='Дата посещения')
    quantity = models.PositiveIntegerField(
        default=1, validators=[MinValueValidator(1), MaxValueValidator(20)],
        verbose_name='Количество'
    )
    unit_price = models.DecimalField(
        max_digits=8, decimal_places=2,
        verbose_name='Цена за единицу'
    )
    total_price = models.DecimalField(
        max_digits=10, decimal_places=2,
        verbose_name='Итоговая сумма'
    )
    status = models.CharField(
        max_length=10, choices=STATUS_CHOICES,
        default='paid', verbose_name='Статус'
    )
    purchase_date = models.DateTimeField(auto_now_add=True, verbose_name='Дата покупки')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Билет'
        verbose_name_plural = 'Билеты'
        ordering = ['-purchase_date']

    def __str__(self):
        return f'Билет #{self.pk} — {self.user.username} на {self.visit_date.strftime("%d/%m/%Y")}'

    def save(self, *args, **kwargs):
        if not self.unit_price:
            self.unit_price = self.ticket_type.get_price_for_date(self.visit_date)
        base = self.unit_price * self.quantity
        if self.promo_code and self.promo_code.is_valid_now:
            discount = base * (self.promo_code.discount_percent / 100)
            self.total_price = base - discount
        else:
            self.total_price = base
        super().save(*args, **kwargs)
