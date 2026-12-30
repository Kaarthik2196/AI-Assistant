"""
services/search_service.py — GoF: Facade
─────────────────────────────────────────
Provides typeahead search suggestions derived from the user's own chat history.

Responsibilities:
  - Accept a partial query string and a user email.
  - Delegate history retrieval to the existing CacheService (no direct Redis access).
  - Return deduplicated, case-insensitively matched prompt strings (top-10).

Design notes:
  - Single Responsibility: this class only handles search suggestion logic.
  - Depends on CacheService (high-level abstraction), not on Redis directly (DIP).
  - CacheService is unchanged — no OCP violation.
"""

from api.services.cache_service import CacheService

_MAX_SUGGESTIONS: int = 10


class SearchService:
    """Facade for typeahead search over the user's chat history."""

    def __init__(self) -> None:
        self._cache = CacheService()

    def get_suggestions(self, user_email: str, query: str) -> list[str]:
        """
        Return up to _MAX_SUGGESTIONS prompt strings from the user's chat history
        that contain `query` as a case-insensitive substring.

        Args:
            user_email: The email of the authenticated user.
            query:      The partial search term typed by the user.

        Returns:
            A deduplicated list of matching prompt strings, most-recent first.
        """
        if not user_email or not query or len(query.strip()) < 2:
            return []

        q = query.strip().lower()
        history: list[dict] = self._cache.get_history(user_email)

        seen: set[str] = set()
        suggestions: list[str] = []

        for record in history:
            prompt: str = record.get("prompt", "")
            if not prompt:
                continue
            if q in prompt.lower() and prompt not in seen:
                seen.add(prompt)
                suggestions.append(prompt)
                if len(suggestions) >= _MAX_SUGGESTIONS:
                    break

        return suggestions
