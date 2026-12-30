from django.apps import AppConfig


class ApiConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "api"

    def ready(self) -> None:
        """
        Trigger infrastructure initialisation on Django startup.
        Starts the SentenceTransformer background loader and sets up the
        RediSearch vector index.
        """
        import api.infrastructure.embedding  # noqa: F401 — side-effect import
