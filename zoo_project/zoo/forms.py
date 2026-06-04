from django import forms
from django.core.validators import RegexValidator
from .models import Animal, FeedingSchedule, Staff, Premises, Complex, AnimalSpecies


phone_regex = RegexValidator(
    regex=r'^\+375 \((29|33|44|25)\) \d{3}-\d{2}-\d{2}$',
    message='Формат: +375 (29) XXX-XX-XX'
)


class AnimalFilterForm(forms.Form):
    """Форма фильтрации списка животных."""
    q = forms.CharField(
        required=False, label='Поиск',
        widget=forms.TextInput(attrs={
            'placeholder': 'Поиск по имени, виду, семейству…',
            'class': 'form-control',
        })
    )
    family = forms.ChoiceField(
        required=False, label='Семейство',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    complex = forms.ChoiceField(
        required=False, label='Комплекс',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    continent = forms.ChoiceField(
        required=False, label='Континент',
        choices=[('', 'Все континенты')] + [
            ('africa', 'Африка'), ('asia', 'Азия'),
            ('europe', 'Европа'), ('north_america', 'Сев. Америка'),
            ('south_america', 'Юж. Америка'), ('australia', 'Австралия'),
            ('antarctica', 'Антарктида'),
        ],
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    recent_only = forms.BooleanField(
        required=False, label='Только новые поступления (6 мес.)',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    sort = forms.ChoiceField(
        required=False, label='Сортировка',
        choices=[
            ('name', 'По имени (А→Я)'),
            ('-name', 'По имени (Я→А)'),
            ('-admission_date', 'Сначала новые'),
            ('admission_date', 'Сначала старые'),
            ('species__name', 'По виду'),
            ('premises__name', 'По помещению'),
        ],
        widget=forms.Select(attrs={'class': 'form-select'})
    )


class AnimalForm(forms.ModelForm):
    """Форма создания/редактирования животного."""
    class Meta:
        model = Animal
        fields = [
            'name', 'species', 'premises', 'caretaker',
            'admission_date', 'birth_year', 'gender',
            'photo', 'description', 'facts',
            'weight', 'height', 'habitat_countries',
            'feed_types', 'is_active',
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Имя или кличка животного',
            }),
            'species': forms.Select(attrs={'class': 'form-select'}),
            'premises': forms.Select(attrs={'class': 'form-select'}),
            'caretaker': forms.Select(attrs={'class': 'form-select'}),
            'admission_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'birth_year': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1900, 'max': 2100,
            }),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 4,
            }),
            'facts': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
                'placeholder': 'Интересные факты об этом животном',
            }),
            'weight': forms.NumberInput(attrs={
                'class': 'form-control', 'step': '0.01',
                'placeholder': 'кг',
            }),
            'height': forms.NumberInput(attrs={
                'class': 'form-control', 'step': '0.01',
                'placeholder': 'м',
            }),
            'habitat_countries': forms.SelectMultiple(attrs={'class': 'form-select', 'size': '5'}),
            'feed_types': forms.SelectMultiple(attrs={'class': 'form-select', 'size': '4'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_birth_year(self):
        # СЕРВЕРНАЯ ВАЛИДАЦИЯ: год рождения не в будущем
        from datetime import date
        year = self.cleaned_data.get('birth_year')
        if year and year > date.today().year:
            raise forms.ValidationError('Год рождения не может быть в будущем.')
        return year


class FeedingScheduleForm(forms.ModelForm):
    class Meta:
        model = FeedingSchedule
        fields = ['animal', 'feed_type', 'day_of_week', 'time', 'amount', 'notes']
        widgets = {
            'animal': forms.Select(attrs={'class': 'form-select'}),
            'feed_type': forms.Select(attrs={'class': 'form-select'}),
            'day_of_week': forms.Select(attrs={'class': 'form-select'}),
            'time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control', 'step': '0.01',
            }),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


class StaffSearchForm(forms.Form):
    """Форма поиска сотрудников по комплексу."""
    complex = forms.ChoiceField(
        required=False,
        label='Комплекс/Зал',
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import Complex
        self.fields['complex'].choices = [('', 'Все комплексы')] + [
            (c.pk, c.name) for c in Complex.objects.all()
        ]
