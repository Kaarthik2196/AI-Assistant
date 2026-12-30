"""
views/chat_views.py
────────────────────
Thin HTTP layer for chat endpoints.
Delegates entirely to services and the AI provider factory/router.
Copied from monolith. Unchanged.
"""

from django.contrib.auth.models import User
from django.http import JsonResponse

from api.ai_providers.factory import AIProviderFactory
from api.ai_providers.router import ModelRouter
from api.services.cache_service import CacheService
from api.services.quota_service import QuotaService
from .base import BaseView


class ChatView(BaseView):
    """
    POST /api/chat/
    Accepts both JSON and multipart/form-data (for document uploads).
    """

    allowed_method = "POST"

    def __init__(self) -> None:
        self._cache = CacheService()
        self._quota = QuotaService()
        self._router = ModelRouter()

    def process(self, request, data, files) -> JsonResponse:
        is_multipart = hasattr(files, "getlist")
        user_message: str = data.get("message", "")
        default_model = "gemini-3.5-flash-lite" if is_multipart else "gemini-3.5-flash"
        selected_model: str = data.get("model", default_model)
        user_email: str = data.get("user_email", "")
        uploaded_documents: list = files.getlist("documents") if is_multipart else []

        if not user_message and not uploaded_documents:
            return JsonResponse({"error": "No message or documents provided"}, status=400)
        if not user_email:
            return JsonResponse({"error": "Authentication required. Please log in."}, status=401)

        try:
            user = User.objects.get(username=user_email)
        except User.DoesNotExist:
            return JsonResponse({"error": "User not found."}, status=404)

        quota = self._quota.get_or_create(user)
        if not self._quota.has_credits(quota):
            return JsonResponse(
                {"error": "Insufficient quota. Please add credits to your account."},
                status=403,
            )

        if selected_model == "auto":
            selected_model = self._router.route(
                user_message, has_documents=bool(uploaded_documents)
            )

        cached_response, embedding_bytes = self._cache.lookup(user_message)
        if cached_response:
            return JsonResponse({"response": cached_response})

        try:
            provider = AIProviderFactory.create(selected_model)
            result = provider.generate(user_message, uploaded_documents)
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=500)
        except Exception as exc:
            print(f"Provider error ({selected_model}): {exc}")
            return JsonResponse({"error": str(exc)}, status=500)

        if result.cost > 0:
            self._quota.deduct_cost(quota, result.cost)

        self._cache.store(
            user_message, result.text, selected_model, user_email, embedding_bytes
        )

        return JsonResponse({"response": result.text})


class ChatHistoryView(BaseView):
    """GET /api/chat-history/?email=<user_email>"""

    allowed_method = "GET"

    def __init__(self) -> None:
        self._cache = CacheService()

    def process(self, request, data, files) -> JsonResponse:
        user_email: str = data.get("email", "")
        if not user_email:
            return JsonResponse({"error": "User email required"}, status=400)
        history = self._cache.get_history(user_email)
        return JsonResponse({"history": history})
