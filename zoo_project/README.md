# 🦁 Минский зоопарк — Django Web Application

**Лабораторная работа №5 | Вариант 8 — Зоопарк**

---

## Стек технологий

| Компонент | Технология |
|-----------|-----------|
| Backend   | Django 4.2 + Python 3.11 |
| БД (local)| SQLite |
| БД (prod) | PostgreSQL 16 |
| CSS       | Bootstrap 5.3 + кастомный CSS |
| Графики   | Chart.js 4.4 (фронтенд) + matplotlib 3.9 (серверная генерация PNG) |
| Деплой    | Gunicorn + WhiteNoise |
| Контейнер | Docker + docker-compose |
| Тесты     | pytest-django (121 тест, покрытие 87%) |
| API 1     | Open-Meteo (погода, бесплатно) |
| API 2     | Wikipedia REST API (справка, бесплатно) |

---

## 🚀 Быстрый запуск (локально)

### 1. Клонировать репозиторий

```bash
git clone https://github.com/ustinbuhovets/zoo_project.git
cd zoo_project
```

### 2. Создать виртуальное окружение и установить зависимости

```bash
python -m venv venv
source venv/bin/activate          # Linux/Mac
# или: venv\Scripts\activate      # Windows

pip install -r requirements.txt
```

### 3. Настроить переменные окружения

```bash
cp .env.example .env
# Файл .env уже настроен для локальной разработки с SQLite
```

### 4. Применить миграции

```bash
python manage.py migrate
```

### 5. Заполнить базу тестовыми данными

```bash
python manage.py populate_db
```

Создаётся:
- ✅ Суперпользователь: `admin` / `admin123`
- ✅ Сотрудник: `zookeeper1` / `pass1234`
- ✅ Посетитель: `visitor1` / `pass1234`
- ✅ 12 животных (10+ требование выполнено)
- ✅ 5 комплексов, 10 помещений, 12 видов, 8 семейств
- ✅ Новости, термины, контакты, вакансии, промокоды, типы билетов

### 6. Собрать статику

```bash
python manage.py collectstatic --noinput
```

### 7. Запустить сервер

```bash
python manage.py runserver
```

Открыть в браузере: **http://127.0.0.1:8000/**

---

## 🐳 Запуск через Docker (с PostgreSQL)

```bash
# Собрать образ и запустить
docker compose up --build

# В фоне:
docker compose up -d --build
```

Приложение будет доступно на **http://localhost:8000/**

> ⚠️ Для деплоя образа: `docker tag zoo_project:latest username/zoo_project:latest && docker push username/zoo_project:latest`

---

## 🧪 Запуск тестов

```bash
# Тесты работают «из коробки» — настройки берутся из pytest.ini
# (зоопроект использует zoo_project.settings_test: статика без manifest)
pytest

# С покрытием (omit для populate_db настроен в .coveragerc)
pytest --cov --cov-report=term-missing

# Только быстрые unit-тесты моделей
pytest zoo/tests.py -k "Model" -v
```

> Текущее состояние: **121 тест, покрытие 87%** (требование ≥80% выполнено).

---

## 📋 Структура проекта

```
zoo_project/
├── zoo/              # Основное приложение (животные, помещения, статистика)
│   ├── models.py     # AnimalFamily, AnimalSpecies, Premises, Staff, Animal...
│   ├── admin.py      # Расширенная панель администратора
│   ├── views.py      # CRUD + статистика + внешние API
│   ├── forms.py      # Формы с валидацией
│   ├── urls.py       # URL с re_path (regex)
│   ├── tests.py      # 121 тест
│   └── management/commands/populate_db.py
├── accounts/         # Аутентификация и профили пользователей
├── pages/            # Общие страницы (новости, отзывы, промокоды...)
├── api/              # REST API (защищён от неавторизованных запросов)
├── parallel/         # Демо многозадачности (Threading/Multiprocessing/Asyncio)
├── templates/        # HTML шаблоны
├── static/           # CSS, JS, изображения
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

---

## 📄 Страницы сайта

| URL | Страница | Доступ |
|-----|----------|--------|
| `/` | Главная (последняя статья + погода) | Все |
| `/animals/` | Список животных (поиск, фильтр, сортировка) | Все |
| `/animals/<id>/` | Детали животного + Wikipedia | Все |
| `/statistics/` | Статистика + графики (matplotlib PNG + Chart.js) | Все |
| `/statistics/chart.png` | График matplotlib (серверная генерация PNG) | Все |
| `/premises/` | Помещения по комплексам | Все |
| `/about/` | О компании + история | Все |
| `/news/` | Новости | Все |
| `/glossary/` | Словарь терминов / FAQ | Все |
| `/contacts/` | Контакты | Все |
| `/privacy/` | Политика конфиденциальности | Все |
| `/vacancies/` | Вакансии (активные + архив) | Все |
| `/reviews/` | Отзывы + форма добавления | Форма — только auth |
| `/promo/` | Промокоды + проверка | Все |
| `/tickets/buy/` | Купить билет | Auth |
| `/tickets/my/` | Мои билеты (просмотр) | Auth |
| `/tickets/<id>/edit/` | Редактировать билет (свой) | Auth |
| `/tickets/<id>/cancel/` | Отменить билет (свой) | Auth |
| `/accounts/profile/` | Личный кабинет | Auth |
| `/staff/` | Список сотрудников | Admin/Staff |
| `/staff/my-animals/` | Кабинет сотрудника | Staff |
| `/parallel/` | Демо многозадачности | Все |
| `/admin/` | Панель Django Admin | Superuser |
| `/api/animals/` | API: список животных | Auth (JSON) |
| `/api/statistics/` | API: статистика | Auth (JSON) |
| `/api/weather/` | API: погода | Auth (JSON) |
| `/api/wikipedia/` | API: Wikipedia справка | Auth (JSON) |

---

## 👥 Роли пользователей

| Роль | Возможности |
|------|------------|
| **Superuser (admin)** | Полный доступ, CRUD всех объектов, Django Admin |
| **Staff (сотрудник)** | Просмотр своих животных, расписания кормления |
| **Visitor (посетитель)** | Покупка билетов, отзывы, просмотр промокодов |
| **Анонимный** | Просмотр животных, новостей, общих страниц |

---

## 🔌 Внешние API

### 1. Open-Meteo (погода)
- URL: `https://api.open-meteo.com/v1/forecast`
- Бесплатно, без API-ключа
- Используется на главной странице (виджет погоды)
- Собственный endpoint: `GET /api/weather/`

### 2. Wikipedia REST API (справка о животных)
- URL: `https://en.wikipedia.org/api/rest_v1/page/summary/{title}`
- Бесплатно, без API-ключа
- Используется на странице деталей животного
- Собственный endpoint: `GET /api/wikipedia/?title=Tiger`

---

## 🏗️ Выполненные требования

- [x] Модели с **OneToOneField**, **ForeignKey**, **ManyToManyField**
- [x] CRUD для всех моделей (включая управление билетами пользователем: create/read/update/delete)
- [x] Панель Admin с фильтрацией, поиском, inline-редактированием
- [x] Аутентификация и авторизация (регистрация, вход, выход)
- [x] Разграничение прав (superuser / staff / visitor / anonymous)
- [x] 12 животных (10+ требование)
- [x] 2 сторонних API (Open-Meteo + Wikipedia)
- [x] URL с `re_path` (регулярные выражения)
- [x] Статистика (среднее, медиана, мин/макс по весу и возрасту)
- [x] Часовой пояс, текущая дата в формате DD/MM/YYYY, календарь
- [x] Телефон в формате `+375 (29) XXX-XX-XX`
- [x] Возрастное ограничение 18+
- [x] Визуализация: matplotlib (PNG, бэкенд) + Chart.js (doughnut, bar, line)
- [x] Поиск и сортировка
- [x] 121 тест (покрытие 87%, ≥80%)
- [x] Logging (5 уровней, файловый + консольный, уровень из конфига)
- [x] CSS (Bootstrap 5 + кастомный)
- [x] Валидация форм (server-side + client-side)
- [x] API защищён от неавторизованных запросов (401)
- [x] Dockerfile + docker-compose (SQLite локально, PostgreSQL в продакшене)
- [x] Общие страницы: главная, о компании, новости, словарь, контакты, конфиденциальность, вакансии, отзывы, промокоды
- [x] ⭐ Бонус: многозадачность (Threading / Multiprocessing / Asyncio)

---

## 📦 Деплой на Render.com

1. Создать новый **Web Service** на render.com
2. Подключить GitHub репозиторий
3. Build Command: `pip install -r requirements.txt && python manage.py migrate && python manage.py collectstatic --noinput && python manage.py populate_db`
4. Start Command: `gunicorn zoo_project.wsgi:application`
5. Добавить переменные из `.env.example` (DATABASE_URL → PostgreSQL от Render)

---

*Лабораторная работа №5 | BSUIR | Вариант 8 — Зоопарк*
