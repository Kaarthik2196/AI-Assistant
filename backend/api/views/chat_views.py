"""
views/chat_views.py
────────────────────
Thin HTTP layer for chat endpoints.
Delegates entirely to services and the AI provider factory/router.
"""

from django.contrib.auth.models import User
from django.http import JsonResponse

from api.infrastructure.clients import get_gemini_client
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
        # ── Parse inputs — handles both multipart and JSON ────────────────────
        is_multipart = hasattr(files, "getlist")
        user_message: str = data.get("message", "")
        # Multipart clients default to a lighter model
        default_model = "gemini-3.5-flash-lite" if is_multipart else "gemini-3.5-flash"
        selected_model: str = data.get("model", default_model)
        user_email: str = data.get("user_email", "")
        uploaded_documents: list = files.getlist("documents") if is_multipart else []

        # ── Input validation ──────────────────────────────────────────────────
        if not user_message and not uploaded_documents:
            return JsonResponse(
                {"error": "No message or documents provided"}, status=400
            )
        if not user_email:
            return JsonResponse(
                {"error": "Authentication required. Please log in."}, status=401
            )

        # ── Auth & quota check ────────────────────────────────────────────────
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

        # ── MCP Connector context injection ───────────────────────────────────
        # Fetch live data from all active connectors and prepend as a system
        # context block so the AI is aware of the user's real-time tool data.
        try:
            from api.services.connector_service import ConnectorService
            mcp_context = ConnectorService().build_context_block(user)
        except Exception as mcp_exc:
            print(f"MCP context build error: {mcp_exc}")
            mcp_context = ""

        enriched_message = (
            f"{mcp_context}\n\n{user_message}" if mcp_context else user_message
        )

        # ── Auto-routing (Strategy selection) ────────────────────────────────
        if selected_model == "auto":
            selected_model = self._router.route(
                user_message, has_documents=bool(uploaded_documents)
            )

        # ── Cache lookup (Facade) ─────────────────────────────────────────────
        cached_response, embedding_bytes = self._cache.lookup(user_message)
        if cached_response:
            return JsonResponse({"response": cached_response})

        # ── AI generation (Factory + Strategy) ───────────────────────────────
        try:
            provider = AIProviderFactory.create(selected_model)
            result = provider.generate(enriched_message, uploaded_documents)
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=500)
        except Exception as exc:
            print(f"Provider error ({selected_model}): {exc}")
            return JsonResponse({"error": str(exc)}, status=500)

        # ── Credit deduction for paid providers ───────────────────────────────
        if result.cost > 0:
            self._quota.deduct_cost(quota, result.cost)

        # ── Persist to cache + history (Facade) ───────────────────────────────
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


class TransliterateSpeechView(BaseView):
    """
    POST /api/transliterate/
    Accepts JSON: {"text": "vanakkam enna panreenga"}
    Returns JSON: {"native_text": "வணக்கம் என்ன பண்றீங்க"}
    Converts Romanized speech transcripts (Tanglish, Hinglish, Telugish, etc.)
    into native script while leaving pure English as-is.
    """

    allowed_method = "POST"

    def process(self, request, data, files) -> JsonResponse:
        text = data.get("text", "").strip()
        if not text:
            return JsonResponse({"native_text": ""})

        # If already native script (Unicode > 0x0700), return as-is
        if any(ord(char) > 0x0700 for char in text):
            return JsonResponse({"native_text": text})

        try:
            client = get_gemini_client()
            prompt = (
                "Convert the following speech-to-text transcript into its corresponding native script. "
                "If it is a Romanized non-English or Indian language (such as Tanglish, Hinglish, Telugish, etc.), "
                "output ONLY the native script (e.g. Tamil, Hindi, Telugu, Malayalam, etc.). "
                "If it is English, output it as-is. Output ONLY the converted text and nothing else.\n\n"
                f"Input: {text}"
            )
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )
            converted = response.text.strip() if response.text else text
            return JsonResponse({"native_text": converted})
        except Exception as exc:
            print(f"Transliteration error: {exc}")
            return JsonResponse({"native_text": text})

