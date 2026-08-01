"""Application configuration for the news app."""

from django.apps import AppConfig


class NewsConfig(AppConfig):
    """Configure the news app and register its signal handlers."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'news'

    def ready(self):
        """Import signals after Django has loaded the application registry."""
        import news.signals  # noqa: F401
