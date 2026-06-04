"""
Команда для наполнения базы данных тестовыми данными.
Создаёт: комплексы, помещения, виды, семейства, животных (10+),
сотрудников, новости, термины, контакты, вакансии, отзывы, промокоды.

Запуск: python manage.py populate_db
"""
import logging
from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone

logger = logging.getLogger('zoo')


class Command(BaseCommand):
    help = 'Наполнение базы данных тестовыми данными для демонстрации'

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING('🦁 Начинаем наполнение базы данных...'))

        self._create_superuser()
        self._create_zoo_data()
        self._create_pages_data()
        self._create_staff_users()
        self._create_demo_user_content()

        self.stdout.write(self.style.SUCCESS('✅ База данных успешно заполнена!'))
        self.stdout.write('   👤 Суперпользователь: admin / admin123')
        self.stdout.write('   👤 Сотрудник: zookeeper1 / pass1234')
        self.stdout.write('   👤 Посетитель: visitor1 / pass1234')

    def _create_superuser(self):
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@zoo.by', 'admin123')
            self.stdout.write('  ✓ Создан суперпользователь: admin')

    def _create_zoo_data(self):
        from zoo.models import (
            AnimalFamily, AnimalSpecies, FeedType, Country,
            Complex, Premises, Position, Staff, Animal, FeedingSchedule
        )
        from accounts.models import UserProfile

        # ── Семейства животных ──────────────────────────────────
        families_data = [
            ('Кошачьи', 'Крупные и малые кошки'),
            ('Псовые', 'Волки, лисы, собаки'),
            ('Медвежьи', 'Медведи всех видов'),
            ('Обезьяны', 'Приматы (исключая людей)'),
            ('Слоновые', 'Крупнейшие наземные млекопитающие'),
            ('Жирафовые', 'Жирафы и окапи'),
            ('Птицы', 'Различные виды птиц'),
            ('Рептилии', 'Змеи, ящерицы, черепахи'),
        ]
        families = {}
        for name, desc in families_data:
            f, _ = AnimalFamily.objects.get_or_create(name=name, defaults={'description': desc})
            families[name] = f
        self.stdout.write(f'  ✓ Семейства: {len(families)}')

        # ── Виды корма ──────────────────────────────────────────
        feeds_data = [
            ('Мясо свежее', 'Говядина, конина', 'кг'),
            ('Рыба', 'Морская и речная рыба', 'кг'),
            ('Фрукты и ягоды', 'Бананы, яблоки, виноград', 'кг'),
            ('Овощи', 'Морковь, капуста, тыква', 'кг'),
            ('Зерно и злаки', 'Пшеница, овёс, кукуруза', 'кг'),
            ('Насекомые', 'Сверчки, червяки', 'г'),
            ('Молоко', 'Коровье и козье молоко', 'л'),
            ('Листья и ветви', 'Свежая зелень деревьев', 'кг'),
        ]
        feeds = {}
        for name, desc, unit in feeds_data:
            f, _ = FeedType.objects.get_or_create(name=name, defaults={'description': desc, 'unit': unit})
            feeds[name] = f
        self.stdout.write(f'  ✓ Виды корма: {len(feeds)}')

        # ── Страны ──────────────────────────────────────────────
        countries_data = [
            ('Россия', 'RU'), ('Беларусь', 'BY'), ('Африка (общее)', 'AF'),
            ('Индия', 'IN'), ('Китай', 'CN'), ('Австралия', 'AU'),
            ('Бразилия', 'BR'), ('Канада', 'CA'), ('Кения', 'KE'),
            ('Индонезия', 'ID'), ('Аргентина', 'AR'), ('Норвегия', 'NO'),
        ]
        countries = {}
        for name, code in countries_data:
            c, _ = Country.objects.get_or_create(name=name, defaults={'code': code})
            countries[name] = c
        self.stdout.write(f'  ✓ Страны: {len(countries)}')

        # ── Виды животных ───────────────────────────────────────
        species_data = [
            ('Амурский тигр', 'Panthera tigris altaica', families['Кошачьи'],
             8.0, 'asia', 'EN', 'Amur tiger', 'Грозный хищник Дальнего Востока'),
            ('Африканский лев', 'Panthera leo', families['Кошачьи'],
             6.0, 'africa', 'VU', 'Lion', 'Царь зверей'),
            ('Снежный барс', 'Panthera uncia', families['Кошачьи'],
             2.5, 'asia', 'VU', 'Snow leopard', 'Высокогорный хищник'),
            ('Волк серый', 'Canis lupus', families['Псовые'],
             3.0, 'europe', 'LC', 'Wolf', 'Умный стайный хищник'),
            ('Полярный медведь', 'Ursus maritimus', families['Медвежьи'],
             15.0, 'antarctica', 'VU', 'Polar bear', 'Самый крупный наземный хищник'),
            ('Бурый медведь', 'Ursus arctos', families['Медвежьи'],
             12.0, 'europe', 'LC', 'Brown bear', 'Символ России'),
            ('Горилла', 'Gorilla gorilla', families['Обезьяны'],
             15.0, 'africa', 'CR', 'Gorilla', 'Крупнейший примат'),
            ('Шимпанзе', 'Pan troglodytes', families['Обезьяны'],
             5.0, 'africa', 'EN', 'Chimpanzee', 'Ближайший родственник человека'),
            ('Азиатский слон', 'Elephas maximus', families['Слоновые'],
             200.0, 'asia', 'EN', 'Asian elephant', 'Самое крупное наземное животное Азии'),
            ('Жираф', 'Giraffa camelopardalis', families['Жирафовые'],
             35.0, 'africa', 'VU', 'Giraffe', 'Самое высокое животное на планете'),
            ('Страус', 'Struthio camelus', families['Птицы'],
             4.0, 'africa', 'LC', 'Ostrich', 'Самая крупная птица в мире'),
            ('Нильский крокодил', 'Crocodylus niloticus', families['Рептилии'],
             3.0, 'africa', 'LC', 'Nile crocodile', 'Опасный хищник рек Африки'),
        ]
        species = {}
        for name, latin, family, feed, continent, status, wiki, desc in species_data:
            s, _ = AnimalSpecies.objects.get_or_create(
                name=name,
                defaults={
                    'latin_name': latin,
                    'family': family,
                    'daily_feed_amount': feed,
                    'continent': continent,
                    'conservation_status': status,
                    'wikipedia_title': wiki,
                    'description': desc,
                }
            )
            species[name] = s
        self.stdout.write(f'  ✓ Виды животных: {len(species)}')

        # ── Комплексы ───────────────────────────────────────────
        complexes_data = [
            'Комплекс хищников',
            'Комплекс приматов',
            'Африканская саванна',
            'Сибирский лес',
            'Тропический дом',
        ]
        complexes = {}
        for name in complexes_data:
            c, _ = Complex.objects.get_or_create(
                name=name,
                defaults={'description': f'Описание комплекса {name}'}
            )
            complexes[name] = c
        self.stdout.write(f'  ✓ Комплексы: {len(complexes)}')

        # ── Помещения ───────────────────────────────────────────
        premises_data = [
            (1, 'Клетка тигров', complexes['Комплекс хищников'], True, True, 250.0, 3),
            (2, 'Клетка львов', complexes['Комплекс хищников'], False, True, 300.0, 4),
            (3, 'Вольер барсов', complexes['Комплекс хищников'], False, True, 180.0, 2),
            (4, 'Вольер волков', complexes['Сибирский лес'], True, True, 500.0, 6),
            (5, 'Берлога медведей', complexes['Сибирский лес'], True, True, 400.0, 4),
            (6, 'Дом горилл', complexes['Комплекс приматов'], False, True, 350.0, 5),
            (7, 'Вольер шимпанзе', complexes['Комплекс приматов'], True, True, 280.0, 8),
            (8, 'Слоновник', complexes['Африканская саванна'], True, False, 1200.0, 4),
            (9, 'Вольер жирафов', complexes['Африканская саванна'], False, False, 800.0, 3),
            (10, 'Тропическая оранжерея', complexes['Тропический дом'], True, True, 600.0, 10),
        ]
        premises = {}
        for num, name, comp, water, heat, area, cap in premises_data:
            p, _ = Premises.objects.get_or_create(
                number=num,
                defaults={
                    'name': name, 'complex': comp,
                    'has_water': water, 'has_heating': heat,
                    'area': area, 'capacity': cap,
                }
            )
            premises[name] = p
        self.stdout.write(f'  ✓ Помещения: {len(premises)}')

        # ── Должности ───────────────────────────────────────────
        positions_data = [
            ('Смотритель животных', 800.0),
            ('Ветеринар', 1200.0),
            ('Директор зоопарка', 2000.0),
            ('Кассир', 700.0),
            ('Экскурсовод', 750.0),
        ]
        positions = {}
        for name, salary in positions_data:
            pos, _ = Position.objects.get_or_create(name=name, defaults={'salary': salary})
            positions[name] = pos
        self.stdout.write(f'  ✓ Должности: {len(positions)}')

        # ── Сотрудники ──────────────────────────────────────────
        staff_data = [
            ('Иванов', 'Дмитрий', 'Петрович', 'zookeeper1',
             positions['Смотритель животных'], premises['Клетка тигров'],
             '+375 (29) 111-11-11', 'ivanov@zoo.by', date(1985, 3, 15)),
            ('Петрова', 'Анна', 'Сергеевна', 'vet1',
             positions['Ветеринар'], premises['Дом горилл'],
             '+375 (33) 222-22-22', 'petrova@zoo.by', date(1990, 7, 22)),
            ('Сидоров', 'Игорь', 'Николаевич', 'keeper2',
             positions['Смотритель животных'], premises['Слоновник'],
             '+375 (44) 333-33-33', 'sidorov@zoo.by', date(1988, 11, 5)),
        ]
        staff_obj = {}
        for last, first, mid, uname, pos, prem, phone, email, dob in staff_data:
            user, _ = User.objects.get_or_create(
                username=uname,
                defaults={'email': email, 'first_name': first, 'last_name': last}
            )
            if _:
                user.set_password('pass1234')
                user.save()
            profile, _ = UserProfile.objects.get_or_create(
                user=user, defaults={'role': 'staff_member'}
            )
            s, _ = Staff.objects.get_or_create(
                user=user,
                defaults={
                    'first_name': first, 'last_name': last, 'middle_name': mid,
                    'position': pos, 'premises': prem,
                    'phone': phone, 'email': email, 'date_of_birth': dob,
                }
            )
            staff_obj[uname] = s
        self.stdout.write(f'  ✓ Сотрудники: {len(staff_obj)}')

        # ── Животные (12 записей) ───────────────────────────────
        animals_data = [
            ('Амур', species['Амурский тигр'], premises['Клетка тигров'],
             staff_obj['zookeeper1'], date(2019, 5, 10), 2018, 'M',
             'Величественный тигр с ярким полосатым окрасом.',
             'Самый крупный подвид тигра. Занесён в Красную книгу.', 180.5, 1.1, 'animals/tiger.jpg'),
            ('Сима', species['Амурский тигр'], premises['Клетка тигров'],
             staff_obj['zookeeper1'], date(2020, 3, 1), 2019, 'F',
             'Тигрица, рождённая в Хабаровском зоопарке.',
             'Отлично адаптировалась к условиям зоопарка.', 130.0, 0.95, 'animals/tiger.jpg'),
            ('Симба', species['Африканский лев'], premises['Клетка львов'],
             staff_obj['zookeeper1'], date(2018, 8, 15), 2017, 'M',
             'Африканский лев с пышной гривой.',
             'Может издавать рёв, слышный на 8 км.', 190.0, 1.2, 'animals/lion.jpg'),
            ('Нала', species['Африканский лев'], premises['Клетка львов'],
             staff_obj['zookeeper1'], date(2021, 2, 20), 2020, 'F',
             'Молодая львица, привезённая из Германии.',
             'Быстро приняла коллектив.', 120.0, 1.0, 'animals/lion.jpg'),
            ('Ирбис', species['Снежный барс'], premises['Вольер барсов'],
             staff_obj['zookeeper1'], date(2022, 6, 5), 2021, 'M',
             'Снежный барс из горных районов Тянь-Шаня.',
             'Способен перепрыгивать расстояния до 15 метров.', 45.0, 0.6, 'animals/snow_leopard.jpg'),
            ('Акела', species['Волк серый'], premises['Вольер волков'],
             staff_obj['zookeeper1'], date(2017, 11, 3), 2016, 'M',
             'Вожак стаи, серый волк из Беловежской пущи.',
             'Способен развивать скорость до 65 км/ч.', 40.0, 0.75, 'animals/wolf.jpg'),
            ('Мишка', species['Бурый медведь'], premises['Берлога медведей'],
             staff_obj['keeper2'], date(2015, 4, 18), 2014, 'M',
             'Бурый медведь, любитель рыбы и мёда.',
             'Несмотря на размер, умеет лазить по деревьям.', 280.0, 1.5, 'animals/bear.jpg'),
            ('Маша', species['Бурый медведь'], premises['Берлога медведей'],
             staff_obj['keeper2'], date(2016, 9, 7), 2015, 'F',
             'Медведица, мать двух медвежат.',
             'Зимой впадает в спячку до 6 месяцев.', 210.0, 1.3, 'animals/bear.jpg'),
            ('Кинг', species['Горилла'], premises['Дом горилл'],
             staff_obj['vet1'], date(2013, 7, 25), 2008, 'M',
             'Самец гориллы — альфа группы.',
             'Сила рук в 6 раз превышает человеческую.', 180.0, 1.8, 'animals/gorilla.jpg'),
            ('Луна', species['Шимпанзе'], premises['Вольер шимпанзе'],
             staff_obj['vet1'], date(2019, 12, 10), 2018, 'F',
             'Молодая шимпанзе, очень общительная.',
             'Умеет пользоваться простыми инструментами.', 52.0, 1.2, 'animals/chimpanzee.jpg'),
            ('Раджа', species['Азиатский слон'], premises['Слоновник'],
             staff_obj['keeper2'], date(2010, 1, 30), 2003, 'M',
             'Азиатский слон, прибывший из Таиланда.',
             'Может запомнить сотни людей и мест.', 4200.0, 2.8, 'animals/elephant.jpg'),
            ('Жора', species['Жираф'], premises['Вольер жирафов'],
             staff_obj['keeper2'], date(2021, 8, 11), 2020, 'M',
             'Молодой жираф с характерным пятнистым узором.',
             'Язык жирафа достигает 45–50 см в длину.', 900.0, 5.2, 'animals/giraffe.jpg'),
        ]

        for (name, sp, prem, caretaker, admit, birth_yr,
             gender, desc, facts, weight, height, photo) in animals_data:
            a, created = Animal.objects.get_or_create(
                name=name, species=sp,
                defaults={
                    'premises': prem, 'caretaker': caretaker,
                    'admission_date': admit, 'birth_year': birth_yr,
                    'gender': gender, 'description': desc, 'facts': facts,
                    'weight': weight, 'height': height, 'photo': photo,
                }
            )
            if not a.photo:
                a.photo = photo
                a.save(update_fields=['photo'])
            # Добавляем страны
            if sp.name == 'Амурский тигр':
                a.habitat_countries.add(countries['Россия'], countries['Китай'])
                a.feed_types.add(feeds['Мясо свежее'])
            elif 'лев' in sp.name.lower() or 'горилл' in sp.name.lower():
                a.habitat_countries.add(countries['Африка (общее)'], countries['Кения'])
                a.feed_types.add(feeds['Мясо свежее'], feeds['Фрукты и ягоды'])
            elif 'медведь' in sp.name.lower():
                a.habitat_countries.add(countries['Россия'], countries['Беларусь'])
                a.feed_types.add(feeds['Рыба'], feeds['Фрукты и ягоды'], feeds['Мясо свежее'])
            elif 'слон' in sp.name.lower():
                a.habitat_countries.add(countries['Индия'])
                a.feed_types.add(feeds['Листья и ветви'], feeds['Фрукты и ягоды'], feeds['Овощи'])
            else:
                a.feed_types.add(feeds['Мясо свежее'])

        total = Animal.objects.count()
        self.stdout.write(f'  ✓ Животные: {total}')

        # ── Расписание кормления ────────────────────────────────
        import datetime as _dt
        schedule_count = 0
        for idx, a in enumerate(Animal.objects.all()[:8]):
            if a.feeding_schedules.exists():
                continue
            ft = a.feed_types.first() or feeds['Мясо свежее']
            # утреннее и вечернее кормление в будний день
            for day, t, amt in [(idx % 5, _dt.time(9, 0), 3.5), (idx % 5, _dt.time(17, 0), 2.5)]:
                FeedingSchedule.objects.get_or_create(
                    animal=a, feed_type=ft, day_of_week=day, time=t,
                    defaults={'amount': amt, 'notes': 'Плановое кормление'}
                )
                schedule_count += 1
        self.stdout.write(f'  ✓ Расписания кормления добавлены ({schedule_count})')

    def _create_pages_data(self):
        from pages.models import (
            Article, CompanyInfo, CompanyHistory, Term,
            Contact, Vacancy, Review, PromoCode, TicketType
        )
        from django.contrib.auth.models import User

        # ── Информация о компании ───────────────────────────────
        company, _ = CompanyInfo.objects.get_or_create(
            title='Минский зоопарк',
            defaults={
                'text': (
                    'Минский зоопарк — крупнейший зоологический парк Республики Беларусь. '
                    'Основан в 1927 году, расположен в черте города. Площадь зоопарка составляет '
                    'около 20 гектаров. В коллекции — более 400 видов животных со всех континентов.'
                ),
                'founded_year': 1927,
                'address': 'г. Минск, ул. Тимирязева, 4',
                'phone': '+375 (17) 284-05-22',
                'email': 'info@zoo.by',
                'requisites': 'УНП: 100123456, р/с BY20BPSB...',
            }
        )
        for year, event in [
            (1927, 'Основание зоопарка. Первые обитатели: лось, лиса, медведь.'),
            (1950, 'Расширение территории. Открытие комплекса хищников.'),
            (1980, 'Реконструкция вольеров. Поступление слонов из Индии.'),
            (2000, 'Открытие тропического дома.'),
            (2015, 'Запуск программы сохранения редких видов.'),
            (2023, 'Реновация комплекса приматов и цифровизация управления.'),
        ]:
            CompanyHistory.objects.get_or_create(
                company=company, year=year, defaults={'event': event}
            )

        # ── Статьи ──────────────────────────────────────────────
        now = timezone.now()
        articles_data = [
            ('В зоопарк прибыл амурский тигрёнок',
             'Новорождённый тигрёнок уже стал любимцем посетителей.',
             'Подробный текст о тигрёнке...', now - timedelta(days=5)),
            ('День рождения Раджи — азиатскому слону исполнился 21 год',
             'Сотрудники зоопарка поздравили старожила торжественным угощением.',
             'Подробный текст о слоне...', now - timedelta(days=14)),
            ('Редкая горилла Кинг прошёл плановый медосмотр',
             'Ветеринары зафиксировали отличное состояние здоровья самца гориллы.',
             'Подробный текст о горилле...', now - timedelta(days=30)),
            ('Зоопарк запустил программу экологического образования для школьников',
             'Новая образовательная программа охватывает 5 000 детей ежегодно.',
             'Подробный текст о программе...', now - timedelta(days=60)),
        ]
        for title, summary, content, pub_date in articles_data:
            Article.objects.get_or_create(
                title=title,
                defaults={
                    'summary': summary, 'content': content,
                    'published_date': pub_date,
                }
            )
        self.stdout.write(f'  ✓ Статьи созданы')

        # ── Термины / FAQ ───────────────────────────────────────
        terms_data = [
            ('Что такое зоопарк?',
             'Зоопарк — место содержания диких животных в неволе для просвещения и сохранения видов.', 0),
            ('Как часто кормят животных?',
             'Большинство животных кормят 2–3 раза в день по строгому расписанию.', 1),
            ('Что такое охранный статус МСОП?',
             'МСОП (Международный союз охраны природы) классифицирует виды от LC (вне угрозы) до EX (вымерший).', 2),
            ('Можно ли кормить животных?',
             'Самостоятельно кормить животных запрещено. Посетители могут приобрести корм в специально отведённых местах.', 3),
            ('Какие виды занесены в Красную книгу?',
             'В нашем зоопарке обитает более 50 видов, занесённых в Красную книгу МСОП.', 4),
            ('Как проходит ветеринарный осмотр?',
             'Все животные проходят плановый осмотр ежеквартально, а экстренный — по показаниям врача.', 5),
        ]
        for q, a, order in terms_data:
            Term.objects.get_or_create(question=q, defaults={'answer': a, 'order': order})

        # ── Контакты ────────────────────────────────────────────
        contacts_data = [
            ('Ковалёв Александр Иванович', 'Директор', '+375 (17) 284-01-00', 'director@zoo.by',
             'Руководит всеми направлениями деятельности зоопарка.', 0),
            ('Новикова Елена Васильевна', 'Главный ветеринар', '+375 (17) 284-02-00', 'vet@zoo.by',
             'Отвечает за здоровье всех обитателей зоопарка.', 1),
            ('Романов Сергей Олегович', 'Зав. отделом экологического просвещения',
             '+375 (17) 284-03-00', 'edu@zoo.by',
             'Организует экскурсии и образовательные программы.', 2),
        ]
        for name, pos, phone, email, desc, order in contacts_data:
            Contact.objects.get_or_create(
                name=name,
                defaults={
                    'position': pos, 'phone': phone, 'email': email,
                    'description': desc, 'order': order,
                }
            )

        # ── Вакансии ────────────────────────────────────────────
        vacancies_data = [
            ('Смотритель животных', 'Уход за животными, кормление, наблюдение.',
             'Опыт работы с животными от 1 года.', 750, 900, True),
            ('Ветеринарный фельдшер', 'Помощь ветеринару, забор анализов.',
             'Образование: ветеринарное или зоотехническое.', 900, 1100, True),
            ('Экскурсовод', 'Проведение групповых экскурсий по зоопарку.',
             'Хорошее знание биологии, коммуникабельность.', 700, 850, True),
            ('Кассир (архив)', 'Продажа билетов и сувениров.',
             'Опыт работы с кассой.', 650, 750, False),
        ]
        for title, desc, req, sal_from, sal_to, active in vacancies_data:
            Vacancy.objects.get_or_create(
                title=title,
                defaults={
                    'description': desc, 'requirements': req,
                    'salary_from': sal_from, 'salary_to': sal_to,
                    'is_active': active,
                }
            )
        self.stdout.write('  ✓ Вакансии созданы')

        # ── Промокоды ───────────────────────────────────────────
        promos_data = [
            ('WELCOME10', 10.0, 'Скидка для новых посетителей',
             date.today() - timedelta(days=30), date.today() + timedelta(days=90), True),
            ('FAMILY20', 20.0, 'Семейный билет со скидкой',
             date.today() - timedelta(days=10), date.today() + timedelta(days=60), True),
            ('STUDENT15', 15.0, 'Скидка для студентов',
             date.today(), date.today() + timedelta(days=180), True),
            ('OLD30', 30.0, 'Скидка (истёкший)', 
             date.today() - timedelta(days=200), date.today() - timedelta(days=10), False),
        ]
        for code, pct, desc, vf, vu, active in promos_data:
            PromoCode.objects.get_or_create(
                code=code,
                defaults={
                    'discount_percent': pct, 'description': desc,
                    'valid_from': vf, 'valid_until': vu, 'is_active': active,
                }
            )
        self.stdout.write('  ✓ Промокоды созданы')

        # ── Типы билетов ────────────────────────────────────────
        ticket_types_data = [
            ('Взрослый билет', 'Для посетителей старше 18 лет', 10.0, 14.0),
            ('Детский билет (3–17 лет)', 'Для детей от 3 до 17 лет', 6.0, 8.0),
            ('Льготный билет', 'Для пенсионеров, инвалидов, студентов', 5.0, 7.0),
            ('Семейный билет (2+2)', 'Два взрослых и два ребёнка', 28.0, 40.0),
        ]
        for name, desc, wd, we in ticket_types_data:
            TicketType.objects.get_or_create(
                name=name,
                defaults={'description': desc, 'price_weekday': wd, 'price_weekend': we}
            )
        self.stdout.write('  ✓ Типы билетов созданы')

    def _create_staff_users(self):
        """Создаём тестового посетителя."""
        from accounts.models import UserProfile
        user, created = User.objects.get_or_create(
            username='visitor1',
            defaults={'email': 'visitor@example.com', 'first_name': 'Мария', 'last_name': 'Гость'}
        )
        if created:
            user.set_password('pass1234')
            user.save()
            UserProfile.objects.get_or_create(user=user, defaults={'role': 'visitor'})
            self.stdout.write('  ✓ Тестовый посетитель: visitor1')

    def _create_demo_user_content(self):
        """Демонстрационные отзывы и билеты (для наполнения списков)."""
        import datetime as _dt
        from pages.models import Review, TicketType, Ticket

        visitor = User.objects.filter(username='visitor1').first()
        admin = User.objects.filter(username='admin').first()
        users = [u for u in (visitor, admin) if u]
        if not users:
            return

        # ── Отзывы ──────────────────────────────────────────────
        reviews_data = [
            ('Мария', 5, 'Прекрасный зоопарк! Дети в восторге от приматов и тигров.'),
            ('Андрей', 4, 'Хорошие вольеры, чисто и ухоженно. Не хватило кафе рядом со львами.'),
            ('Ольга', 5, 'Отдельное спасибо смотрителям — животные явно ухожены и здоровы.'),
            ('Дмитрий', 3, 'Неплохо, но в выходные слишком много людей у слонов.'),
            ('Екатерина', 5, 'Очень понравилась программа кормления, ходим всей семьёй каждый месяц.'),
        ]
        if Review.objects.count() == 0:
            for i, (name, rating, text) in enumerate(reviews_data):
                Review.objects.create(
                    user=users[i % len(users)], name=name,
                    rating=rating, text=text, is_approved=True
                )
            self.stdout.write(f'  ✓ Отзывы созданы ({Review.objects.count()})')

        # ── Билеты ──────────────────────────────────────────────
        if visitor and Ticket.objects.count() == 0:
            tt = TicketType.objects.first()
            if tt:
                today = _dt.date.today()
                for days, qty in [(3, 2), (7, 1), (14, 4)]:
                    visit = today + _dt.timedelta(days=days)
                    Ticket.objects.create(
                        user=visitor, ticket_type=tt, visit_date=visit,
                        quantity=qty, unit_price=tt.get_price_for_date(visit),
                        total_price=0, status='paid',
                    )
                self.stdout.write(f'  ✓ Билеты созданы ({Ticket.objects.count()})')
