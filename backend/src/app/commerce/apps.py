from django.apps import AppConfig


class CommerceConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "app.commerce"

    def ready(self) -> None:
        import app.commerce.signals  # noqa: F401
