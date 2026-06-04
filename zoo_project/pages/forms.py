from django import forms
from .models import Review, PromoCode, Ticket, TicketType
from datetime import date


class ReviewForm(forms.ModelForm):
    """Форма добавления отзыва."""
    class Meta:
        model = Review
        fields = ['name', 'rating', 'text']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ваше имя',
            }),
            'rating': forms.Select(
                choices=[(i, f'{"★" * i}{"☆" * (5 - i)} ({i}/5)') for i in range(1, 6)],
                attrs={'class': 'form-select'}
            ),
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Напишите ваш отзыв о посещении зоопарка...',
            }),
        }
        labels = {
            'name': 'Ваше имя',
            'rating': 'Оценка',
            'text': 'Отзыв',
        }

    def clean_text(self):
        # СЕРВЕРНАЯ ВАЛИДАЦИЯ: минимальная длина отзыва
        text = self.cleaned_data.get('text', '')
        if len(text.strip()) < 10:
            raise forms.ValidationError('Отзыв должен содержать не менее 10 символов.')
        return text


class TicketBuyForm(forms.Form):
    """Форма покупки билета."""
    ticket_type = forms.ModelChoiceField(
        queryset=TicketType.objects.filter(is_active=True),
        label='Тип билета',
        widget=forms.Select(attrs={'class': 'form-select', 'id': 'id_ticket_type'})
    )
    visit_date = forms.DateField(
        label='Дата посещения',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    quantity = forms.IntegerField(
        label='Количество билетов',
        min_value=1, max_value=20,
        initial=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 20})
    )
    promo_code = forms.CharField(
        required=False,
        label='Промокод',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите промокод (если есть)',
        })
    )

    def clean_visit_date(self):
        # СЕРВЕРНАЯ ВАЛИДАЦИЯ: дата посещения не в прошлом
        visit_date = self.cleaned_data.get('visit_date')
        if visit_date and visit_date < date.today():
            raise forms.ValidationError('Дата посещения не может быть в прошлом.')
        return visit_date

    def clean_promo_code(self):
        # СЕРВЕРНАЯ ВАЛИДАЦИЯ: промокод существует и действителен
        code = self.cleaned_data.get('promo_code', '').strip().upper()
        if not code:
            return None
        try:
            promo = PromoCode.objects.get(code__iexact=code)
            if not promo.is_valid_now:
                raise forms.ValidationError('Промокод недействителен или истёк.')
            return promo
        except PromoCode.DoesNotExist:
            raise forms.ValidationError('Промокод не найден.')


class TicketEditForm(forms.Form):
    """Форма редактирования билета пользователем (Update в CRUD)."""
    visit_date = forms.DateField(
        label='Дата посещения',
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    quantity = forms.IntegerField(
        label='Количество билетов',
        min_value=1, max_value=20,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 20})
    )

    # Серверная валидация: дата посещения не может быть в прошлом
    def clean_visit_date(self):
        visit_date = self.cleaned_data.get('visit_date')
        if visit_date and visit_date < date.today():
            raise forms.ValidationError('Дата посещения не может быть в прошлом.')
        return visit_date


class PromoCheckForm(forms.Form):
    code = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите код для проверки',
        })
    )
