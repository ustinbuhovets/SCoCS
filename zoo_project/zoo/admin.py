import logging
from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from django.db.models import Count
from django.urls import reverse
from datetime import timedelta
from django.utils import timezone

from .models import (
    AnimalFamily, AnimalSpecies, FeedType, Country,
    Complex, Premises, Position, Staff, Animal, FeedingSchedule
)

logger = logging.getLogger('zoo')


# ─────────────────────────────────────────────────────────────
# Inlines
# ─────────────────────────────────────────────────────────────

class AnimalSpeciesInline(admin.TabularInline):
    model = AnimalSpecies
    extra = 1
    fields = ('name', 'latin_name', 'daily_feed_amount', 'continent', 'conservation_status')
    show_change_link = True


class PremisesInline(admin.TabularInline):
    model = Premises
    extra = 1
    fields = ('number', 'name', 'has_water', 'has_heating', 'area', 'capacity')
    show_change_link = True


class StaffInline(admin.TabularInline):
    model = Staff
    extra = 0
    fields = ('user', 'first_name', 'last_name', 'position', 'phone', 'is_active')
    show_change_link = True
    readonly_fields = ('user',)


class AnimalInline(admin.TabularInline):
    model = Animal
    extra = 0
    fields = ('name', 'species', 'caretaker', 'admission_date', 'birth_year', 'is_active')
    show_change_link = True
    readonly_fields = ()


class FeedingScheduleInline(admin.TabularInline):
    model = FeedingSchedule
    extra = 1
    fields = ('day_of_week', 'time', 'feed_type', 'amount', 'notes')


# ─────────────────────────────────────────────────────────────
# ModelAdmin classes
# ─────────────────────────────────────────────────────────────

@admin.register(AnimalFamily)
class AnimalFamilyAdmin(admin.ModelAdmin):
    list_display = ('name', 'species_count', 'description_short', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [AnimalSpeciesInline]

    @admin.display(description='Видов')
    def species_count(self, obj):
        return obj.species.count()

    @admin.display(description='Описание')
    def description_short(self, obj):
        return obj.description[:60] + '…' if len(obj.description) > 60 else obj.description


@admin.register(AnimalSpecies)
class AnimalSpeciesAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'latin_name', 'family', 'continent',
        'daily_feed_amount', 'conservation_status', 'animal_count'
    )
    list_filter = ('family', 'continent', 'conservation_status')
    search_fields = ('name', 'latin_name', 'family__name')
    readonly_fields = ('created_at', 'updated_at')
    list_select_related = ('family',)

    @admin.display(description='Животных в зоопарке')
    def animal_count(self, obj):
        count = obj.animals.filter(is_active=True).count()
        url = reverse('admin:zoo_animal_changelist') + f'?species__id={obj.pk}'
        return format_html('<a href="{}">{}</a>', url, count)


@admin.register(FeedType)
class FeedTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'unit', 'animal_count', 'description_short')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')

    @admin.display(description='Животных (этот корм)')
    def animal_count(self, obj):
        return obj.animals.filter(is_active=True).count()

    @admin.display(description='Описание')
    def description_short(self, obj):
        return obj.description[:60] + '…' if len(obj.description) > 60 else obj.description


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'animal_count')
    search_fields = ('name', 'code')

    @admin.display(description='Животных с этой родиной')
    def animal_count(self, obj):
        return obj.animals.filter(is_active=True).count()


@admin.register(Complex)
class ComplexAdmin(admin.ModelAdmin):
    list_display = ('name', 'premises_count', 'total_animals', 'daily_feed_display', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [PremisesInline]

    @admin.display(description='Помещений')
    def premises_count(self, obj):
        return obj.premises.count()

    @admin.display(description='Животных')
    def total_animals(self, obj):
        return obj.total_animals

    @admin.display(description='Корм/сутки (кг)')
    def daily_feed_display(self, obj):
        return f'{obj.daily_feed_total:.1f} кг'


@admin.register(Premises)
class PremisesAdmin(admin.ModelAdmin):
    list_display = (
        'number', 'name', 'complex', 'has_water_icon',
        'has_heating_icon', 'area', 'animal_count_display', 'is_full_badge'
    )
    list_filter = ('complex', 'has_water', 'has_heating')
    search_fields = ('name', 'number', 'complex__name')
    readonly_fields = ('created_at', 'updated_at')
    list_select_related = ('complex',)
    inlines = [AnimalInline, StaffInline]

    @admin.display(description='Водоём', boolean=True)
    def has_water_icon(self, obj):
        return obj.has_water

    @admin.display(description='Отопление', boolean=True)
    def has_heating_icon(self, obj):
        return obj.has_heating

    @admin.display(description='Животных')
    def animal_count_display(self, obj):
        count = obj.animal_count
        return format_html('<b>{}</b> / {}', count, obj.capacity)

    @admin.display(description='Заполненность')
    def is_full_badge(self, obj):
        pct = (obj.animal_count / obj.capacity * 100) if obj.capacity else 0
        color = '#dc3545' if pct >= 100 else '#fd7e14' if pct >= 75 else '#198754'
        return format_html(
            '<span style="color:{};font-weight:bold">{:.0f}%</span>',
            color, pct
        )


@admin.register(Position)
class PositionAdmin(admin.ModelAdmin):
    list_display = ('name', 'salary', 'staff_count')
    search_fields = ('name',)

    @admin.display(description='Сотрудников')
    def staff_count(self, obj):
        return obj.staff.filter(is_active=True).count()


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = (
        'full_name', 'position', 'premises_link', 'phone',
        'email', 'age', 'hire_date', 'is_active'
    )
    list_filter = ('position', 'premises__complex', 'is_active')
    search_fields = ('first_name', 'last_name', 'middle_name', 'phone', 'email')
    readonly_fields = ('age', 'created_at', 'updated_at', 'photo_preview')
    list_select_related = ('position', 'premises', 'premises__complex')
    list_editable = ('is_active',)
    date_hierarchy = 'hire_date'
    fieldsets = (
        ('Личные данные', {
            'fields': ('user', 'first_name', 'last_name', 'middle_name',
                       'date_of_birth', 'age', 'photo', 'photo_preview')
        }),
        ('Рабочая информация', {
            'fields': ('position', 'premises', 'hire_date', 'is_active')
        }),
        ('Контакты', {
            'fields': ('phone', 'email')
        }),
        ('Системные', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    @admin.display(description='Помещение')
    def premises_link(self, obj):
        if obj.premises:
            url = reverse('admin:zoo_premises_change', args=[obj.premises.pk])
            return format_html('<a href="{}">{}</a>', url, obj.premises.name)
        return '—'

    @admin.display(description='Фото')
    def photo_preview(self, obj):
        if obj.photo:
            return format_html(
                '<img src="{}" style="max-height:80px;border-radius:8px;" />',
                obj.photo.url
            )
        return '—'


@admin.register(Animal)
class AnimalAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'species_link', 'family_name', 'premises_link',
        'caretaker_link', 'admission_date', 'is_recent_badge',
        'gender', 'weight', 'is_active'
    )
    list_filter = (
        'is_active', 'gender', 'species__family',
        'species__continent', 'premises__complex',
        'admission_date'
    )
    search_fields = (
        'name', 'species__name', 'species__family__name',
        'premises__name', 'caretaker__last_name', 'description'
    )
    readonly_fields = (
        'is_recent', 'age_estimate', 'created_at', 'updated_at', 'photo_preview'
    )
    filter_horizontal = ('habitat_countries', 'feed_types')
    date_hierarchy = 'admission_date'
    list_select_related = ('species', 'species__family', 'premises', 'premises__complex', 'caretaker')
    list_editable = ('is_active',)
    save_on_top = True
    fieldsets = (
        ('Основные данные', {
            'fields': ('name', 'species', 'gender', 'birth_year', 'age_estimate',
                       'photo', 'photo_preview', 'is_active')
        }),
        ('Размещение', {
            'fields': ('premises', 'caretaker', 'admission_date', 'is_recent')
        }),
        ('Физические параметры', {
            'fields': ('weight', 'height'),
            'classes': ('collapse',)
        }),
        ('Описание', {
            'fields': ('description', 'facts')
        }),
        ('Места обитания и корм', {
            'fields': ('habitat_countries', 'feed_types')
        }),
        ('Системные', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    inlines = [FeedingScheduleInline]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related(
            'species', 'species__family', 'premises', 'premises__complex', 'caretaker'
        )

    @admin.display(description='Вид', ordering='species__name')
    def species_link(self, obj):
        url = reverse('admin:zoo_animalspecies_change', args=[obj.species.pk])
        return format_html('<a href="{}">{}</a>', url, obj.species.name)

    @admin.display(description='Семейство')
    def family_name(self, obj):
        return obj.species.family.name

    @admin.display(description='Помещение')
    def premises_link(self, obj):
        url = reverse('admin:zoo_premises_change', args=[obj.premises.pk])
        return format_html('<a href="{}">{}</a>', url, obj.premises.name)

    @admin.display(description='Смотрящий')
    def caretaker_link(self, obj):
        if obj.caretaker:
            url = reverse('admin:zoo_staff_change', args=[obj.caretaker.pk])
            return format_html('<a href="{}">{}</a>', url, obj.caretaker.full_name)
        return '—'

    @admin.display(description='Новое поступление', boolean=True)
    def is_recent_badge(self, obj):
        return obj.is_recent

    @admin.display(description='Фото')
    def photo_preview(self, obj):
        if obj.photo:
            return format_html(
                '<img src="{}" style="max-height:120px;border-radius:8px;" />',
                obj.photo.url
            )
        return '—'

    def log_change(self, request, object, message):
        super().log_change(request, object, message)
        logger.info(f'Admin changed Animal: {object.name} by {request.user.username}')

    def log_addition(self, request, object, message):
        super().log_addition(request, object, message)
        logger.info(f'Admin added Animal: {object.name} by {request.user.username}')

    def log_deletion(self, request, object, object_repr):
        super().log_deletion(request, object, object_repr)
        logger.warning(f'Admin deleted Animal: {object_repr} by {request.user.username}')

    # Custom action: mark as inactive
    @admin.action(description='Отметить как "Покинул зоопарк"')
    def mark_inactive(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} животных отмечено как покинувшие зоопарк.')

    @admin.action(description='Отметить как активные')
    def mark_active(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} животных активировано.')

    actions = ['mark_inactive', 'mark_active']


@admin.register(FeedingSchedule)
class FeedingScheduleAdmin(admin.ModelAdmin):
    list_display = ('animal', 'day_of_week', 'time', 'feed_type', 'amount', 'notes_short')
    list_filter = ('day_of_week', 'feed_type', 'animal__premises__complex')
    search_fields = ('animal__name', 'feed_type__name', 'notes')
    list_select_related = ('animal', 'feed_type', 'animal__premises')
    readonly_fields = ('created_at', 'updated_at')

    @admin.display(description='Примечания')
    def notes_short(self, obj):
        return obj.notes[:50] + '…' if len(obj.notes) > 50 else obj.notes
