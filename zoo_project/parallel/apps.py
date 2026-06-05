from django.apps import AppConfig
class ParallelConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'parallel'
    verbose_name = 'Многозадачность (демо)'
