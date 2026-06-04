"""Настройки для запуска тестов.

Отличия от продакшена:
  * простое хранилище статики (не требует collectstatic / manifest);
  * быстрый хэшер паролей;
  * локальная SQLite.
Запуск: pytest (DJANGO_SETTINGS_MODULE берётся из pytest.ini).
"""
from .settings import *  # noqa

# Статика без манифеста WhiteNoise — тесты не требуют collectstatic
STATICFILES_STORAGE = 'django.contrib.staticfiles.storage.StaticFilesStorage'
WHITENOISE_AUTOREFRESH = True

# Быстрый хэшер для ускорения тестов
PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']

# Меньше шума в логах при тестах
LOGGING['loggers']['zoo']['level'] = 'WARNING'
