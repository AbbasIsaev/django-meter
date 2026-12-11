from django.apps import AppConfig


class MeterConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'meter'
    verbose_name = 'Счётчики'

    def ready(self):
        import meter.signals  # noqa: F401
