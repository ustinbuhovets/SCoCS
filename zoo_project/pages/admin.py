from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Article, CompanyInfo, CompanyHistory, Term,
    Contact, Vacancy, Review, PromoCode, TicketType, Ticket
)


class CompanyHistoryInline(admin.TabularInline):
    model = CompanyHistory
    extra = 1
    fields = ('year', 'event')


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_published', 'published_date', 'created_at', 'image_preview')
    list_filter = ('is_published', 'published_date')
    search_fields = ('title', 'summary', 'content')
    list_editable = ('is_published',)
    readonly_fields = ('created_at', 'updated_at', 'image_preview')
    date_hierarchy = 'published_date'

    @admin.display(description='Фото')
    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="max-height:60px;border-radius:4px" />', obj.image.url)
        return '—'


@admin.register(CompanyInfo)
class CompanyInfoAdmin(admin.ModelAdmin):
    list_display = ('title', 'founded_year', 'address', 'email')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [CompanyHistoryInline]


@admin.register(Term)
class TermAdmin(admin.ModelAdmin):
    list_display = ('question', 'date_added', 'order')
    search_fields = ('question', 'answer')
    list_editable = ('order',)
    readonly_fields = ('date_added', 'updated_at')


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'position', 'phone', 'email', 'order', 'photo_preview')
    search_fields = ('name', 'position', 'email')
    list_editable = ('order',)
    readonly_fields = ('created_at', 'updated_at', 'photo_preview')

    @admin.display(description='Фото')
    def photo_preview(self, obj):
        if obj.photo:
            return format_html('<img src="{}" style="max-height:50px;border-radius:50%" />', obj.photo.url)
        return '—'


@admin.register(Vacancy)
class VacancyAdmin(admin.ModelAdmin):
    list_display = ('title', 'salary_display', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('title', 'description', 'requirements')
    list_editable = ('is_active',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'rating', 'date', 'is_approved', 'text_short')
    list_filter = ('rating', 'is_approved', 'date')
    search_fields = ('name', 'text', 'user__username')
    list_editable = ('is_approved',)
    readonly_fields = ('date',)

    @admin.display(description='Отзыв')
    def text_short(self, obj):
        return obj.text[:80] + '…' if len(obj.text) > 80 else obj.text


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = (
        'code', 'discount_percent', 'valid_from', 'valid_until',
        'is_active', 'times_used', 'usage_limit', 'is_valid_badge'
    )
    list_filter = ('is_active',)
    search_fields = ('code', 'description')
    list_editable = ('is_active',)
    readonly_fields = ('created_at', 'updated_at', 'times_used')

    @admin.display(description='Статус')
    def is_valid_badge(self, obj):
        if obj.is_valid_now:
            return format_html('<span style="color:#198754;font-weight:bold">✓ Активен</span>')
        if obj.is_archived:
            return format_html('<span style="color:#6c757d">⌛ Архив</span>')
        return format_html('<span style="color:#dc3545">✗ Неактивен</span>')


@admin.register(TicketType)
class TicketTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'price_weekday', 'price_weekend', 'is_active')
    list_editable = ('is_active',)
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'user', 'ticket_type', 'visit_date',
        'quantity', 'unit_price', 'total_price', 'status', 'purchase_date'
    )
    list_filter = ('status', 'ticket_type', 'visit_date')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('purchase_date', 'created_at', 'updated_at', 'total_price', 'unit_price')
    date_hierarchy = 'visit_date'
