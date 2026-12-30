from django.apps import AppConfig


class ApiConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "api"

    def ready(self) -> None:
        """
        Trigger infrastructure initialisation on Django startup.

        Importing `embedding` here ensures:
          • The SentenceTransformer background loader thread is started.
          • The RediSearch vector index is created/verified.
        This mirrors what the old monolithic views.py did at module-load time.
        """
        import api.infrastructure.embedding  # noqa: F401 — side-effect import
