from django.apps import AppConfig


class BaseConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'base'

    def ready(self):
        # Import signal handlers so they get registered when Django boots.
        from . import signals  # noqa: F401
