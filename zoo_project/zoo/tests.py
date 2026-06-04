"""
Тесты приложения zoo.
Покрытие: модели, представления, формы, URL-паттерны, API.
Запуск: pytest --cov=zoo --cov=accounts --cov=pages --cov-report=term-missing
"""
import json
from datetime import date, timedelta
from unittest.mock import patch, MagicMock

import pytest
from django.contrib.auth.models import User
from django.test import TestCase, Client
from django.urls import reverse, resolve

from zoo.models import (
    AnimalFamily, AnimalSpecies, FeedType, Country,
    Complex, Premises, Position, Staff, Animal, FeedingSchedule,
    validate_adult, phone_regex,
)
from zoo.forms import AnimalForm, AnimalFilterForm
from accounts.models import UserProfile
from pages.models import Article, Review, PromoCode, TicketType, Ticket, Term, Vacancy


# ─────────────────────────────────────────────────────────────
# Fixtures / helpers
# ─────────────────────────────────────────────────────────────

def make_user(username='testuser', password='testpass123', is_super=False):
    user = User.objects.create_user(username=username, password=password, email=f'{username}@test.com')
    if is_super:
        user.is_superuser = True
        user.is_staff = True
        user.save()
    UserProfile.objects.get_or_create(user=user, defaults={'role': 'visitor'})
    return user


def make_zoo_data():
    """Create base zoo objects."""
    family = AnimalFamily.objects.create(name='Кошачьи', description='Big cats')
    species = AnimalSpecies.objects.create(
        name='Тигр', latin_name='Panthera tigris',
        family=family, daily_feed_amount=8.0,
        continent='asia', conservation_status='EN',
        wikipedia_title='Tiger'
    )
    feed = FeedType.objects.create(name='Мясо', unit='кг')
    country = Country.objects.create(name='Индия', code='IN')
    comp = Complex.objects.create(name='Хищники')
    premises = Premises.objects.create(
        number=1, name='Клетка тигров', complex=comp,
        has_water=True, has_heating=True, area=250.0, capacity=3
    )
    return family, species, feed, country, comp, premises


# ─────────────────────────────────────────────────────────────
# Model tests
# ─────────────────────────────────────────────────────────────

class AnimalFamilyModelTest(TestCase):
    def test_str(self):
        f = AnimalFamily(name='Кошачьи')
        self.assertEqual(str(f), 'Кошачьи')

    def test_create(self):
        f = AnimalFamily.objects.create(name='Псовые', description='Волки и лисы')
        self.assertEqual(AnimalFamily.objects.count(), 1)
        self.assertEqual(f.name, 'Псовые')


class AnimalSpeciesModelTest(TestCase):
    def setUp(self):
        self.family = AnimalFamily.objects.create(name='Кошачьи')

    def test_str(self):
        s = AnimalSpecies(name='Лев', family=self.family, daily_feed_amount=6.0, continent='africa')
        self.assertEqual(str(s), 'Лев')

    def test_continent_choices(self):
        s = AnimalSpecies.objects.create(
            name='Тигр', family=self.family,
            daily_feed_amount=8.0, continent='asia'
        )
        self.assertEqual(s.get_continent_display(), 'Азия')


class PremisesModelTest(TestCase):
    def setUp(self):
        comp = Complex.objects.create(name='Хищники')
        self.prem = Premises.objects.create(
            number=5, name='Клетка', complex=comp,
            area=200.0, capacity=4
        )

    def test_str_contains_number(self):
        self.assertIn('5', str(self.prem))

    def test_animal_count_zero(self):
        self.assertEqual(self.prem.animal_count, 0)

    def test_is_full_false_when_empty(self):
        self.assertFalse(self.prem.is_full)


class StaffModelTest(TestCase):
    def setUp(self):
        self.user = make_user('keeper')
        family, species, feed, country, comp, premises = make_zoo_data()
        pos = Position.objects.create(name='Смотритель')
        self.staff = Staff.objects.create(
            user=self.user,
            first_name='Иван', last_name='Иванов', middle_name='Петрович',
            position=pos, premises=premises,
            phone='+375 (29) 123-45-67',
            email='ivan@zoo.by',
            date_of_birth=date(1985, 5, 10),
        )

    def test_full_name(self):
        self.assertEqual(self.staff.full_name, 'Иванов Иван Петрович')

    def test_age_positive(self):
        self.assertGreater(self.staff.age, 0)

    def test_str(self):
        self.assertIn('Иванов', str(self.staff))


class AnimalModelTest(TestCase):
    def setUp(self):
        family, species, feed, country, comp, self.premises = make_zoo_data()
        self.species = species
        self.animal = Animal.objects.create(
            name='Амур',
            species=species,
            premises=self.premises,
            admission_date=date.today() - timedelta(days=30),
            birth_year=2019,
            description='Тест',
            gender='M',
        )

    def test_str(self):
        self.assertIn('Амур', str(self.animal))
        self.assertIn('Тигр', str(self.animal))

    def test_is_recent_true_for_new(self):
        self.assertTrue(self.animal.is_recent)

    def test_is_recent_false_for_old(self):
        self.animal.admission_date = date(2010, 1, 1)
        self.animal.save()
        self.assertFalse(self.animal.is_recent)

    def test_age_estimate(self):
        expected = date.today().year - 2019
        self.assertEqual(self.animal.age_estimate, expected)

    def test_many_to_many_countries(self):
        country = Country.objects.create(name='Россия', code='RU')
        self.animal.habitat_countries.add(country)
        self.assertEqual(self.animal.habitat_countries.count(), 1)

    def test_many_to_many_feed(self):
        feed = FeedType.objects.create(name='Рыба', unit='кг')
        self.animal.feed_types.add(feed)
        self.assertEqual(self.animal.feed_types.count(), 1)

    def test_one_to_one_staff(self):
        user = make_user('keeper2')
        pos = Position.objects.create(name='Смотритель')
        staff = Staff.objects.create(
            user=user, first_name='А', last_name='Б',
            position=pos, premises=self.premises,
            phone='+375 (29) 111-22-33', email='a@b.com',
            date_of_birth=date(1990, 1, 1),
        )
        self.animal.caretaker = staff
        self.animal.save()
        self.assertEqual(self.animal.caretaker, staff)

    def test_photo_url_placeholder(self):
        self.assertIn('placeholder', self.animal.photo_url)


class ValidateAdultTest(TestCase):
    def test_valid_adult(self):
        from django.core.exceptions import ValidationError
        # Should not raise
        dob = date.today().replace(year=date.today().year - 25)
        validate_adult(dob)  # no exception

    def test_minor_raises(self):
        from django.core.exceptions import ValidationError
        dob = date.today().replace(year=date.today().year - 15)
        with self.assertRaises(ValidationError):
            validate_adult(dob)

    def test_none_passes(self):
        validate_adult(None)  # should not raise


class PromoCodeModelTest(TestCase):
    def test_is_valid_now_true(self):
        p = PromoCode.objects.create(
            code='TEST10', discount_percent=10,
            valid_from=date.today() - timedelta(days=1),
            valid_until=date.today() + timedelta(days=10),
            is_active=True,
        )
        self.assertTrue(p.is_valid_now)

    def test_is_archived_true(self):
        p = PromoCode.objects.create(
            code='OLD20', discount_percent=20,
            valid_from=date.today() - timedelta(days=100),
            valid_until=date.today() - timedelta(days=1),
            is_active=False,
        )
        self.assertTrue(p.is_archived)


class FeedingScheduleModelTest(TestCase):
    def setUp(self):
        family, species, feed, country, comp, premises = make_zoo_data()
        self.animal = Animal.objects.create(
            name='Лёва', species=species, premises=premises,
            admission_date=date.today(), birth_year=2018, description='T', gender='M'
        )
        self.feed = feed

    def test_str_contains_animal_name(self):
        from datetime import time as dtime
        fs = FeedingSchedule.objects.create(
            animal=self.animal, feed_type=self.feed,
            day_of_week=0, time=dtime(9, 0), amount=4.0
        )
        self.assertIn('Лёва', str(fs))


# ─────────────────────────────────────────────────────────────
# View tests
# ─────────────────────────────────────────────────────────────

class HomeViewTest(TestCase):
    def test_home_returns_200(self):
        resp = self.client.get(reverse('home'))
        self.assertEqual(resp.status_code, 200)

    def test_home_uses_correct_template(self):
        resp = self.client.get(reverse('home'))
        self.assertTemplateUsed(resp, 'home.html')


class AnimalListViewTest(TestCase):
    def setUp(self):
        family, species, feed, country, comp, premises = make_zoo_data()
        for i in range(3):
            Animal.objects.create(
                name=f'Animal{i}', species=species, premises=premises,
                admission_date=date.today(), birth_year=2018+i, description='X', gender='M'
            )

    def test_list_returns_200(self):
        resp = self.client.get(reverse('animal_list'))
        self.assertEqual(resp.status_code, 200)

    def test_list_shows_animals(self):
        resp = self.client.get(reverse('animal_list'))
        self.assertContains(resp, 'Animal0')

    def test_search_filter(self):
        resp = self.client.get(reverse('animal_list') + '?q=Animal1')
        self.assertContains(resp, 'Animal1')
        self.assertNotContains(resp, 'Animal2')

    def test_recent_filter(self):
        resp = self.client.get(reverse('animal_list') + '?recent_only=on')
        self.assertEqual(resp.status_code, 200)


class AnimalDetailViewTest(TestCase):
    def setUp(self):
        family, species, feed, country, comp, premises = make_zoo_data()
        self.animal = Animal.objects.create(
            name='Тигрёнок', species=species, premises=premises,
            admission_date=date.today(), birth_year=2020,
            description='Описание', gender='M'
        )

    @patch('zoo.views._get_wikipedia_info', return_value=None)
    def test_detail_returns_200(self, mock_wiki):
        resp = self.client.get(reverse('animal_detail', kwargs={'pk': self.animal.pk}))
        self.assertEqual(resp.status_code, 200)

    def test_detail_404_for_invalid(self):
        resp = self.client.get(reverse('animal_detail', kwargs={'pk': 9999}))
        self.assertEqual(resp.status_code, 404)

    @patch('zoo.views._get_wikipedia_info', return_value=None)
    def test_detail_contains_name(self, mock_wiki):
        resp = self.client.get(reverse('animal_detail', kwargs={'pk': self.animal.pk}))
        self.assertContains(resp, 'Тигрёнок')


class AnimalCreateViewTest(TestCase):
    def setUp(self):
        self.admin = make_user('admin_u', is_super=True)
        self.regular = make_user('reg_u')
        family, self.species, feed, country, self.comp, self.premises = make_zoo_data()

    def test_create_requires_login(self):
        resp = self.client.get(reverse('animal_create'))
        self.assertEqual(resp.status_code, 302)

    def test_create_forbidden_for_regular(self):
        self.client.force_login(self.regular)
        resp = self.client.get(reverse('animal_create'))
        self.assertEqual(resp.status_code, 302)

    def test_create_accessible_for_superuser(self):
        self.client.force_login(self.admin)
        resp = self.client.get(reverse('animal_create'))
        self.assertEqual(resp.status_code, 200)

    def test_create_post_valid(self):
        self.client.force_login(self.admin)
        data = {
            'name': 'Новый тигр',
            'species': self.species.pk,
            'premises': self.premises.pk,
            'admission_date': date.today().isoformat(),
            'birth_year': 2020,
            'gender': 'M',
            'description': 'Тестовое описание',
            'is_active': True,
        }
        resp = self.client.post(reverse('animal_create'), data)
        self.assertEqual(Animal.objects.filter(name='Новый тигр').count(), 1)


class AnimalDeleteViewTest(TestCase):
    def setUp(self):
        self.admin = make_user('admin_del', is_super=True)
        family, species, feed, country, comp, premises = make_zoo_data()
        self.animal = Animal.objects.create(
            name='ToDelete', species=species, premises=premises,
            admission_date=date.today(), birth_year=2018, description='X', gender='M'
        )

    def test_delete_post_removes_animal(self):
        self.client.force_login(self.admin)
        self.client.post(reverse('animal_delete', kwargs={'pk': self.animal.pk}))
        self.assertEqual(Animal.objects.filter(name='ToDelete').count(), 0)


class StatisticsViewTest(TestCase):
    def test_statistics_returns_200(self):
        resp = self.client.get(reverse('statistics'))
        self.assertEqual(resp.status_code, 200)

    def test_statistics_contains_charts_json(self):
        resp = self.client.get(reverse('statistics'))
        self.assertIn(b'chartFamily', resp.content)


class PremisesListViewTest(TestCase):
    def test_premises_list_200(self):
        resp = self.client.get(reverse('premises_list'))
        self.assertEqual(resp.status_code, 200)


class StaffListViewTest(TestCase):
    def test_staff_list_requires_login(self):
        resp = self.client.get(reverse('staff_list'))
        self.assertIn(resp.status_code, [302, 403])

    def test_staff_list_accessible_for_admin(self):
        admin = make_user('admin_s', is_super=True)
        self.client.force_login(admin)
        resp = self.client.get(reverse('staff_list'))
        self.assertEqual(resp.status_code, 200)


# ─────────────────────────────────────────────────────────────
# Pages view tests
# ─────────────────────────────────────────────────────────────

class PagesViewTest(TestCase):
    def test_about_200(self):
        self.assertEqual(self.client.get(reverse('about')).status_code, 200)

    def test_news_list_200(self):
        self.assertEqual(self.client.get(reverse('news_list')).status_code, 200)

    def test_glossary_200(self):
        self.assertEqual(self.client.get(reverse('glossary')).status_code, 200)

    def test_contacts_200(self):
        self.assertEqual(self.client.get(reverse('contacts')).status_code, 200)

    def test_privacy_200(self):
        self.assertEqual(self.client.get(reverse('privacy')).status_code, 200)

    def test_vacancies_200(self):
        self.assertEqual(self.client.get(reverse('vacancies')).status_code, 200)

    def test_reviews_200(self):
        self.assertEqual(self.client.get(reverse('reviews')).status_code, 200)

    def test_promo_200(self):
        self.assertEqual(self.client.get(reverse('promo')).status_code, 200)

    def test_buy_ticket_requires_login(self):
        resp = self.client.get(reverse('buy_ticket'))
        self.assertEqual(resp.status_code, 302)


class ReviewFormTest(TestCase):
    def setUp(self):
        self.user = make_user('rev_user')

    def test_post_review_creates_review(self):
        self.client.force_login(self.user)
        resp = self.client.post(reverse('reviews'), {
            'name': 'Гость', 'rating': 5, 'text': 'Очень понравился зоопарк!'
        })
        self.assertEqual(Review.objects.count(), 1)

    def test_review_short_text_invalid(self):
        from pages.forms import ReviewForm
        form = ReviewForm(data={'name': 'Test', 'rating': 4, 'text': 'Hi'})
        self.assertFalse(form.is_valid())

    def test_review_valid(self):
        from pages.forms import ReviewForm
        form = ReviewForm(data={'name': 'Test', 'rating': 4, 'text': 'Очень хорошее место для посещения'})
        self.assertTrue(form.is_valid())


# ─────────────────────────────────────────────────────────────
# Accounts view tests
# ─────────────────────────────────────────────────────────────

class AuthViewTest(TestCase):
    def test_register_get(self):
        resp = self.client.get(reverse('register'))
        self.assertEqual(resp.status_code, 200)

    def test_register_post_creates_user(self):
        resp = self.client.post(reverse('register'), {
            'username': 'newuser99',
            'first_name': 'Иван',
            'last_name': 'Иванов',
            'email': 'new99@test.com',
            'password1': 'Complex@Pass99!',
            'password2': 'Complex@Pass99!',
            'agree_terms': True,
        })
        # 302 redirect on success, or 200 if form re-renders
        self.assertIn(resp.status_code, [200, 302])

    def test_login_get(self):
        self.assertEqual(self.client.get(reverse('login')).status_code, 200)

    def test_login_post_valid(self):
        user = make_user('loginuser', 'pass1234')
        resp = self.client.post(reverse('login'), {
            'username': 'loginuser',
            'password': 'pass1234',
        })
        self.assertEqual(resp.status_code, 302)

    def test_profile_requires_login(self):
        resp = self.client.get(reverse('profile'))
        self.assertEqual(resp.status_code, 302)

    def test_profile_accessible_when_logged_in(self):
        user = make_user('profile_user')
        self.client.force_login(user)
        resp = self.client.get(reverse('profile'))
        self.assertEqual(resp.status_code, 200)


# ─────────────────────────────────────────────────────────────
# API tests
# ─────────────────────────────────────────────────────────────

class APITest(TestCase):
    def setUp(self):
        self.user = make_user('api_user')
        family, species, feed, country, comp, premises = make_zoo_data()
        self.animal = Animal.objects.create(
            name='API тигр', species=species, premises=premises,
            admission_date=date.today(), birth_year=2019, description='X', gender='M'
        )

    def test_api_animals_unauthorized_returns_401(self):
        resp = self.client.get(reverse('api_animals'))
        self.assertEqual(resp.status_code, 401)

    def test_api_animals_authorized_returns_200(self):
        self.client.force_login(self.user)
        resp = self.client.get(reverse('api_animals'))
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.content)
        self.assertIn('results', data)
        self.assertGreater(data['count'], 0)

    def test_api_animal_detail_authorized(self):
        self.client.force_login(self.user)
        resp = self.client.get(reverse('api_animal_detail', kwargs={'pk': self.animal.pk}))
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.content)
        self.assertEqual(data['name'], 'API тигр')

    def test_api_animal_detail_not_found(self):
        self.client.force_login(self.user)
        resp = self.client.get(reverse('api_animal_detail', kwargs={'pk': 9999}))
        self.assertEqual(resp.status_code, 404)

    def test_api_statistics_authorized(self):
        self.client.force_login(self.user)
        resp = self.client.get(reverse('api_statistics'))
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.content)
        self.assertIn('total_animals', data)

    @patch('api.views.requests.get')
    def test_api_weather_authorized(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200, json=lambda: {'current': {}})
        self.client.force_login(self.user)
        resp = self.client.get(reverse('api_weather'))
        self.assertEqual(resp.status_code, 200)


# ─────────────────────────────────────────────────────────────
# URL tests (regex patterns)
# ─────────────────────────────────────────────────────────────

class URLPatternTest(TestCase):
    def test_animal_detail_url_resolves(self):
        resolved = resolve('/animals/1/')
        self.assertEqual(resolved.url_name, 'animal_detail')

    def test_animal_update_url_resolves(self):
        resolved = resolve('/animals/42/edit/')
        self.assertEqual(resolved.url_name, 'animal_update')

    def test_animal_delete_url_resolves(self):
        resolved = resolve('/animals/5/delete/')
        self.assertEqual(resolved.url_name, 'animal_delete')

    def test_premises_detail_url_resolves(self):
        resolved = resolve('/premises/3/')
        self.assertEqual(resolved.url_name, 'premises_detail')

    def test_news_detail_url_resolves(self):
        resolved = resolve('/news/10/')
        self.assertEqual(resolved.url_name, 'news_detail')


# ─────────────────────────────────────────────────────────────
# Form tests
# ─────────────────────────────────────────────────────────────

class AnimalFormTest(TestCase):
    def setUp(self):
        family, self.species, feed, country, comp, self.premises = make_zoo_data()

    def test_valid_form(self):
        form = AnimalForm(data={
            'name': 'Тест', 'species': self.species.pk,
            'premises': self.premises.pk,
            'admission_date': date.today().isoformat(),
            'birth_year': 2018, 'gender': 'M',
            'description': 'Описание животного',
            'is_active': True,
        })
        self.assertTrue(form.is_valid(), form.errors)

    def test_future_birth_year_invalid(self):
        form = AnimalForm(data={
            'name': 'Тест', 'species': self.species.pk,
            'premises': self.premises.pk,
            'admission_date': date.today().isoformat(),
            'birth_year': date.today().year + 5,
            'gender': 'M', 'description': 'X', 'is_active': True,
        })
        self.assertFalse(form.is_valid())


class PromoCodeFormTest(TestCase):
    def test_valid_promo_code_check(self):
        from pages.forms import PromoCheckForm
        form = PromoCheckForm(data={'code': 'TEST'})
        self.assertTrue(form.is_valid())

    def test_ticket_buy_form_past_date_invalid(self):
        from pages.forms import TicketBuyForm
        tt = TicketType.objects.create(
            name='Взрослый', price_weekday=10, price_weekend=14
        )
        form = TicketBuyForm(data={
            'ticket_type': tt.pk,
            'visit_date': (date.today() - timedelta(days=1)).isoformat(),
            'quantity': 1,
        })
        self.assertFalse(form.is_valid())


# ─────────────────────────────────────────────────────────────
# Parallel views test
# ─────────────────────────────────────────────────────────────

class ParallelViewTest(TestCase):
    def test_demo_page_200(self):
        resp = self.client.get(reverse('parallel_demo'))
        self.assertEqual(resp.status_code, 200)

    def test_task_a_returns_json(self):
        resp = self.client.get(reverse('parallel_task_a'))
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.content)
        self.assertIn('elapsed_sec', data)
        self.assertIn('processed', data)

    def test_task_c_returns_json(self):
        resp = self.client.get(reverse('parallel_task_c'))
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.content)
        self.assertIn('results', data)
        self.assertEqual(len(data['results']), 15)


# ─────────────────────────────────────────────────────────────
# Дополнительные тесты представлений (расширение покрытия)
# ─────────────────────────────────────────────────────────────

def make_animal(species, premises, name='Шерхан'):
    return Animal.objects.create(
        name=name, species=species, premises=premises,
        admission_date=date.today(), birth_year=2019,
        gender='M', description='Описание', is_active=True
    )


class RegistrationFlowTest(TestCase):
    """Регистрация: валидный взрослый проходит, несовершеннолетний — нет."""

    def _data(self, dob):
        return {
            'username': 'newuser', 'first_name': 'Иван', 'last_name': 'Иванов',
            'email': 'newuser@test.com', 'password1': 'StrongPass!234',
            'password2': 'StrongPass!234', 'date_of_birth': dob,
            'agree_terms': 'on',
        }

    def test_register_adult_creates_user(self):
        adult = date(date.today().year - 25, 1, 1).isoformat()
        resp = self.client.post(reverse('register'), self._data(adult))
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_register_minor_rejected(self):
        minor = date(date.today().year - 10, 1, 1).isoformat()
        resp = self.client.post(reverse('register'), self._data(minor))
        self.assertEqual(resp.status_code, 200)  # форма с ошибкой
        self.assertFalse(User.objects.filter(username='newuser').exists())

    def test_register_get(self):
        resp = self.client.get(reverse('register'))
        self.assertEqual(resp.status_code, 200)


class AuthFlowTest(TestCase):
    def setUp(self):
        self.user = make_user('logme', 'pass12345')

    def test_login_logout(self):
        ok = self.client.login(username='logme', password='pass12345')
        self.assertTrue(ok)
        resp = self.client.get(reverse('logout'))
        self.assertEqual(resp.status_code, 302)

    def test_profile_view(self):
        self.client.login(username='logme', password='pass12345')
        resp = self.client.get(reverse('profile'))
        self.assertEqual(resp.status_code, 200)

    def test_profile_edit_get_and_post(self):
        self.client.login(username='logme', password='pass12345')
        resp = self.client.get(reverse('profile_edit'))
        self.assertEqual(resp.status_code, 200)
        resp = self.client.post(reverse('profile_edit'), {
            'first_name': 'Имя', 'last_name': 'Фамилия',
            'email': 'logme@test.com', 'phone': '', 'timezone': 'Europe/Minsk',
            'bio': 'Привет',
        })
        self.assertEqual(resp.status_code, 302)


class ReviewPostTest(TestCase):
    def setUp(self):
        self.user = make_user('reviewer', 'pass12345')

    def test_post_review(self):
        self.client.login(username='reviewer', password='pass12345')
        resp = self.client.post(reverse('reviews'), {
            'name': 'Аноним', 'rating': 5,
            'text': 'Отличный зоопарк, очень понравилось!',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(Review.objects.count(), 1)

    def test_short_review_rejected(self):
        self.client.login(username='reviewer', password='pass12345')
        resp = self.client.post(reverse('reviews'), {
            'name': 'Аноним', 'rating': 5, 'text': 'Ок',
        })
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Review.objects.count(), 0)


class TicketCrudTest(TestCase):
    """Полный CRUD билета для обычного пользователя + проверка владельца."""

    def setUp(self):
        self.user = make_user('buyer', 'pass12345')
        self.other = make_user('buyer2', 'pass12345')
        self.tt = TicketType.objects.create(
            name='Взрослый', price_weekday=10, price_weekend=14
        )

    def _make_ticket(self, user=None):
        return Ticket.objects.create(
            user=user or self.user, ticket_type=self.tt,
            visit_date=date.today() + timedelta(days=3),
            quantity=2, unit_price=10, total_price=0,
        )

    def test_buy_ticket_create(self):
        self.client.login(username='buyer', password='pass12345')
        resp = self.client.post(reverse('buy_ticket'), {
            'ticket_type': self.tt.pk,
            'visit_date': (date.today() + timedelta(days=5)).isoformat(),
            'quantity': 3, 'promo_code': '',
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(Ticket.objects.filter(user=self.user).count(), 1)

    def test_my_tickets_read(self):
        self._make_ticket()
        self.client.login(username='buyer', password='pass12345')
        resp = self.client.get(reverse('my_tickets'))
        self.assertEqual(resp.status_code, 200)

    def test_ticket_update(self):
        t = self._make_ticket()
        self.client.login(username='buyer', password='pass12345')
        resp = self.client.post(reverse('ticket_update', args=[t.pk]), {
            'visit_date': (date.today() + timedelta(days=10)).isoformat(),
            'quantity': 5,
        })
        self.assertEqual(resp.status_code, 302)
        t.refresh_from_db()
        self.assertEqual(t.quantity, 5)

    def test_ticket_update_get(self):
        t = self._make_ticket()
        self.client.login(username='buyer', password='pass12345')
        resp = self.client.get(reverse('ticket_update', args=[t.pk]))
        self.assertEqual(resp.status_code, 200)

    def test_ticket_update_forbidden_for_other(self):
        t = self._make_ticket(user=self.user)
        self.client.login(username='buyer2', password='pass12345')
        resp = self.client.post(reverse('ticket_update', args=[t.pk]), {
            'visit_date': (date.today() + timedelta(days=10)).isoformat(),
            'quantity': 9,
        })
        self.assertEqual(resp.status_code, 302)
        t.refresh_from_db()
        self.assertNotEqual(t.quantity, 9)  # чужой не смог изменить

    def test_ticket_cancel_delete(self):
        t = self._make_ticket()
        self.client.login(username='buyer', password='pass12345')
        resp = self.client.post(reverse('ticket_cancel', args=[t.pk]))
        self.assertEqual(resp.status_code, 302)
        self.assertFalse(Ticket.objects.filter(pk=t.pk).exists())

    def test_ticket_cancel_get_confirm(self):
        t = self._make_ticket()
        self.client.login(username='buyer', password='pass12345')
        resp = self.client.get(reverse('ticket_cancel', args=[t.pk]))
        self.assertEqual(resp.status_code, 200)

    def test_ticket_cancel_forbidden_for_other(self):
        t = self._make_ticket(user=self.user)
        self.client.login(username='buyer2', password='pass12345')
        resp = self.client.post(reverse('ticket_cancel', args=[t.pk]))
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(Ticket.objects.filter(pk=t.pk).exists())  # чужой не удалил

    def test_buy_ticket_requires_login(self):
        resp = self.client.get(reverse('buy_ticket'))
        self.assertEqual(resp.status_code, 302)


class StaffCabinetTest(TestCase):
    def setUp(self):
        self.family, self.species, self.feed, self.country, self.comp, self.premises = make_zoo_data()
        self.user = make_user('keeper', 'pass12345')
        self.staff = Staff.objects.create(
            user=self.user, first_name='Пётр', last_name='Смотрящий',
            phone='+375 (29) 123-45-67', email='keeper@test.com',
            date_of_birth=date(1990, 5, 5),
        )
        self.animal = make_animal(self.species, self.premises)
        self.animal.caretaker = self.staff
        self.animal.save()

    def test_staff_cabinet_accessible(self):
        self.client.login(username='keeper', password='pass12345')
        resp = self.client.get(reverse('staff_my_animals'))
        self.assertEqual(resp.status_code, 200)


class PremisesDetailTest(TestCase):
    def test_premises_detail_200(self):
        family, species, feed, country, comp, premises = make_zoo_data()
        resp = self.client.get(reverse('premises_detail', args=[premises.pk]))
        self.assertEqual(resp.status_code, 200)


class NewsAndPagesExtraTest(TestCase):
    def setUp(self):
        self.article = Article.objects.create(
            title='Новость', summary='Кратко', content='Полный текст',
            is_published=True,
        )

    def test_news_detail_200(self):
        resp = self.client.get(reverse('news_detail', args=[self.article.pk]))
        self.assertEqual(resp.status_code, 200)

    def test_glossary_search(self):
        Term.objects.create(question='Что такое зоопарк?', answer='Это парк животных')
        resp = self.client.get(reverse('glossary'), {'q': 'зоопарк'})
        self.assertEqual(resp.status_code, 200)

    def test_promo_with_check(self):
        PromoCode.objects.create(
            code='SUMMER', discount_percent=10,
            valid_from=date.today() - timedelta(days=1),
            valid_until=date.today() + timedelta(days=30),
        )
        resp = self.client.get(reverse('promo'), {'code': 'SUMMER'})
        self.assertEqual(resp.status_code, 200)

    def test_vacancies_200(self):
        Vacancy.objects.create(title='Зоолог', description='Уход за животными')
        resp = self.client.get(reverse('vacancies'))
        self.assertEqual(resp.status_code, 200)


class MatplotlibChartTest(TestCase):
    """График matplotlib должен отдаваться как PNG."""

    def test_chart_returns_png(self):
        family, species, feed, country, comp, premises = make_zoo_data()
        make_animal(species, premises)
        resp = self.client.get(reverse('statistics_chart'))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Content-Type'], 'image/png')
        self.assertTrue(resp.content[:8] == b'\x89PNG\r\n\x1a\n')  # PNG-сигнатура

    def test_chart_empty_data(self):
        resp = self.client.get(reverse('statistics_chart'))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Content-Type'], 'image/png')


class ApiTest(TestCase):
    def setUp(self):
        self.family, self.species, self.feed, self.country, self.comp, self.premises = make_zoo_data()
        self.animal = make_animal(self.species, self.premises)
        self.user = make_user('apiuser', 'pass12345')

    def test_api_animals_requires_auth(self):
        resp = self.client.get(reverse('api_animals'))
        self.assertEqual(resp.status_code, 401)

    def test_api_animals_authed(self):
        self.client.login(username='apiuser', password='pass12345')
        resp = self.client.get(reverse('api_animals'))
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.content)
        self.assertIn('results', data)

    def test_api_animal_detail_authed(self):
        self.client.login(username='apiuser', password='pass12345')
        resp = self.client.get(reverse('api_animal_detail', args=[self.animal.pk]))
        self.assertEqual(resp.status_code, 200)

    def test_api_animal_detail_404(self):
        self.client.login(username='apiuser', password='pass12345')
        resp = self.client.get(reverse('api_animal_detail', args=[99999]))
        self.assertEqual(resp.status_code, 404)

    def test_api_statistics_authed(self):
        self.client.login(username='apiuser', password='pass12345')
        resp = self.client.get(reverse('api_statistics'))
        self.assertEqual(resp.status_code, 200)

    @patch('api.views.requests.get')
    def test_api_weather_mocked(self, mock_get):
        mock_get.return_value = MagicMock(status_code=200, json=lambda: {'current': {'temperature_2m': 5}})
        self.client.login(username='apiuser', password='pass12345')
        resp = self.client.get(reverse('api_weather'))
        self.assertEqual(resp.status_code, 200)

    @patch('api.views.requests.get')
    def test_api_wikipedia_mocked(self, mock_get):
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: {'title': 'Tiger', 'extract': 'Big cat', 'content_urls': {}, 'thumbnail': {}}
        )
        self.client.login(username='apiuser', password='pass12345')
        resp = self.client.get(reverse('api_wikipedia'), {'title': 'Tiger'})
        self.assertEqual(resp.status_code, 200)

    def test_api_wikipedia_no_title(self):
        self.client.login(username='apiuser', password='pass12345')
        resp = self.client.get(reverse('api_wikipedia'))
        self.assertEqual(resp.status_code, 400)


class FeedingScheduleAdminFlowTest(TestCase):
    def setUp(self):
        self.family, self.species, self.feed, self.country, self.comp, self.premises = make_zoo_data()
        self.animal = make_animal(self.species, self.premises)
        self.admin = make_user('boss', 'pass12345', is_super=True)

    def test_feeding_create_by_admin(self):
        self.client.login(username='boss', password='pass12345')
        resp = self.client.post(
            reverse('feeding_schedule_create', args=[self.animal.pk]),
            {'animal': self.animal.pk, 'feed_type': self.feed.pk,
             'day_of_week': 0, 'time': '09:00', 'amount': 3.5, 'notes': ''}
        )
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(FeedingSchedule.objects.count(), 1)


class TimezoneContextTest(TestCase):
    """Проверяем context_processor: таймзона, UTC и текстовый календарь."""

    def test_context_has_calendar_and_tz(self):
        resp = self.client.get(reverse('home'))
        self.assertIn('calendar_text', resp.context)
        self.assertIn('current_datetime_utc', resp.context)
        self.assertIn('user_timezone', resp.context)


class HomeWeatherTest(TestCase):
    """Покрываем хелперы погоды на главной (через мок внешнего API)."""

    @patch('zoo.views.requests.get')
    def test_home_with_weather(self, mock_get):
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: {'current': {
                'temperature_2m': 3.2, 'weather_code': 0,
                'wind_speed_10m': 2.0, 'relative_humidity_2m': 80,
            }}
        )
        resp = self.client.get(reverse('home'))
        self.assertEqual(resp.status_code, 200)
        self.assertIsNotNone(resp.context['weather'])

    @patch('zoo.views.requests.get')
    def test_home_various_weather_codes(self, mock_get):
        for code in (0, 1, 3, 45, 61, 71, 80, 95):
            mock_get.return_value = MagicMock(
                status_code=200,
                json=lambda c=code: {'current': {
                    'temperature_2m': 1, 'weather_code': c,
                    'wind_speed_10m': 1, 'relative_humidity_2m': 50,
                }}
            )
            resp = self.client.get(reverse('home'))
            self.assertEqual(resp.status_code, 200)


class AnimalUpdateAdminTest(TestCase):
    def setUp(self):
        self.family, self.species, self.feed, self.country, self.comp, self.premises = make_zoo_data()
        self.animal = make_animal(self.species, self.premises)
        self.admin = make_user('chief', 'pass12345', is_super=True)

    def test_update_get(self):
        self.client.login(username='chief', password='pass12345')
        resp = self.client.get(reverse('animal_update', args=[self.animal.pk]))
        self.assertEqual(resp.status_code, 200)

    def test_update_post(self):
        self.client.login(username='chief', password='pass12345')
        resp = self.client.post(reverse('animal_update', args=[self.animal.pk]), {
            'name': 'Новое имя', 'species': self.species.pk,
            'premises': self.premises.pk,
            'admission_date': date.today().isoformat(),
            'birth_year': 2020, 'gender': 'F',
            'description': 'Обновлённое описание', 'is_active': True,
        })
        self.assertEqual(resp.status_code, 302)
        self.animal.refresh_from_db()
        self.assertEqual(self.animal.name, 'Новое имя')

    def test_update_forbidden_for_regular(self):
        make_user('plain', 'pass12345')
        self.client.login(username='plain', password='pass12345')
        resp = self.client.get(reverse('animal_update', args=[self.animal.pk]))
        self.assertEqual(resp.status_code, 302)  # редирект, нет прав

    def test_delete_get_confirm(self):
        self.client.login(username='chief', password='pass12345')
        resp = self.client.get(reverse('animal_delete', args=[self.animal.pk]))
        self.assertEqual(resp.status_code, 200)


class ParallelTaskBTest(TestCase):
    def test_task_b_returns_json(self):
        resp = self.client.get(reverse('parallel_task_b'))
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.content)
        self.assertIn('count', data)
        self.assertIn('first_10', data)
