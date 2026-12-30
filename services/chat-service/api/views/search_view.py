"""
views/search_view.py — GoF: Template Method (extends BaseView)
───────────────────────────────────────────────────────────────
HTTP layer for the typeahead search endpoint.

Route:
  GET /api/search/?email=<user_email>&q=<partial_query>

Delegates entirely to SearchService. No business logic here.
Follows the exact same pattern as ChatHistoryView in chat_views.py.
"""

from django.http import JsonResponse

from api.services.search_service import SearchService
from .base import BaseView


class SearchView(BaseView):
    """
    GET /api/search/?email=<user_email>&q=<partial_query>

    Returns a JSON list of typeahead suggestions sourced from the user's
    own chat history. The query must be at least 2 characters long.

    Response shape:
        { "suggestions": ["prompt text 1", "prompt text 2", ...] }
    """

    allowed_method = "GET"

    def __init__(self) -> None:
        self._search = SearchService()

    def process(self, request, data, files) -> JsonResponse:
        user_email: str = data.get("email", "").strip()
        query: str      = data.get("q", "").strip()

        if not user_email:
            return JsonResponse({"error": "email required"}, status=400)

        suggestions = self._search.get_suggestions(user_email, query)
        return JsonResponse({"suggestions": suggestions})
