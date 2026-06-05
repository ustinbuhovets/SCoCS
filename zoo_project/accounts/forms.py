from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from .models import UserProfile

phone_regex = RegexValidator(
    regex=r'^\+375 \((29|33|44|25)\) \d{3}-\d{2}-\d{2}$',
    message='Формат: +375 (29) XXX-XX-XX'
)


class CustomUserCreationForm(UserCreationForm):
    """Расширенная форма регистрации."""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'example@email.com',
        }),
        label='Email'
    )
    first_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Имя',
        }),
        label='Имя'
    )
    last_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Фамилия',
        }),
        label='Фамилия'
    )
    phone = forms.CharField(
        max_length=22,
        required=False,
        validators=[phone_regex],
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+375 (29) XXX-XX-XX',
        }),
        label='Телефон'
    )
    date_of_birth = forms.DateField(
        required=True,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
        }),
        label='Дата рождения',
        help_text='Регистрация доступна только лицам старше 18 лет'
    )
    agree_terms = forms.BooleanField(
        required=True,
        label='Я согласен с политикой конфиденциальности',
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email',
                  'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Имя пользователя',
        })
        self.fields['password1'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Пароль',
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Подтвердите пароль',
        })
        self.fields['username'].label = 'Логин'
        self.fields['password1'].label = 'Пароль'
        self.fields['password2'].label = 'Подтверждение пароля'
        # Клиентская валидация 18+: максимально допустимая дата рождения = сегодня - 18 лет
        from datetime import date
        today = date.today()
        max_birth = today.replace(year=today.year - 18)
        self.fields['date_of_birth'].widget.attrs['max'] = max_birth.isoformat()

    def clean_email(self):
        # СЕРВЕРНАЯ ВАЛИДАЦИЯ: email должен быть уникальным
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Пользователь с таким email уже существует.')
        return email

    def clean_date_of_birth(self):
        # СЕРВЕРНАЯ ВАЛИДАЦИЯ: проверка возраста 18+ при регистрации
        from .models import validate_adult
        dob = self.cleaned_data.get('date_of_birth')
        if dob:
            validate_adult(dob)
        return dob

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
            # Signal creates UserProfile; update it with form data
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.phone = self.cleaned_data.get('phone', '')
            dob = self.cleaned_data.get('date_of_birth')
            if dob:
                profile.date_of_birth = dob
            profile.save()
        return user


class CustomLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Логин или email',
        })
        self.fields['password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Пароль',
        })
        self.fields['username'].label = 'Логин'
        self.fields['password'].label = 'Пароль'


class ProfileEditForm(forms.ModelForm):
    """Редактирование профиля пользователя."""
    first_name = forms.CharField(
        max_length=150, required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label='Имя'
    )
    last_name = forms.CharField(
        max_length=150, required=False,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
        label='Фамилия'
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control'}),
        label='Email'
    )

    class Meta:
        model = UserProfile
        fields = ['phone', 'date_of_birth', 'avatar', 'timezone', 'bio']
        widgets = {
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+375 (29) XXX-XX-XX',
            }),
            'date_of_birth': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'avatar': forms.FileInput(attrs={'class': 'form-control'}),
            'timezone': forms.Select(attrs={'class': 'form-select'}),
            'bio': forms.Textarea(attrs={
                'class': 'form-control', 'rows': 3,
            }),
        }
        labels = {
            'phone': 'Телефон',
            'date_of_birth': 'Дата рождения',
            'avatar': 'Фото профиля',
            'timezone': 'Часовой пояс',
            'bio': 'О себе',
        }

    def clean_date_of_birth(self):
        # СЕРВЕРНАЯ ВАЛИДАЦИЯ: проверка возраста 18+ при регистрации
        from .models import validate_adult
        dob = self.cleaned_data.get('date_of_birth')
        if dob:
            validate_adult(dob)
        return dob
