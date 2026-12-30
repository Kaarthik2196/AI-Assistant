"""
views/search_views.py
──────────────────────
Real web search powered by Gemini's Google Search grounding.

GET /api/search/?q=<query>&type=suggest   → typeahead completions
GET /api/search/?q=<query>&type=full      → full web-search results
"""

import json

from django.http import JsonResponse

from api.infrastructure.clients import get_gemini_client
from .base import BaseView


class WebSearchView(BaseView):
    """
    GET /api/search/
    Query params:
        q    – the search query (required)
        type – "suggest" (default) or "full"
    """

    allowed_method = "GET"

    def process(self, request, data, files) -> JsonResponse:
        query: str = data.get("q", "").strip()
        search_type: str = data.get("type", "suggest")

        if not query:
            return JsonResponse({"error": "Query parameter 'q' is required"}, status=400)

        if search_type == "full":
            return self._full_search(query)
        return self._suggest(query)

    # ── Typeahead completions ─────────────────────────────────────────────────

    def _suggest(self, query: str) -> JsonResponse:
        """
        Ask Gemini to generate up to 6 short web-search query completions
        for the partial query.  Fast, uses flash-lite.
        """
        try:
            client = get_gemini_client()
            prompt = (
                "You are a search-query autocomplete engine. "
                "Generate exactly 6 short, realistic web-search query completions "
                f'for the following partial query: "{query}". '
                "Rules:\n"
                "  • Each completion must be a full, standalone query (not just the suffix).\n"
                "  • Keep each completion under 60 characters.\n"
                "  • Return ONLY a JSON array of 6 strings, no explanation, no markdown fences.\n"
                "Example output: [\"query one\", \"query two\", ...]"
            )
            response = client.models.generate_content(
                model="gemini-2.0-flash-lite",
                contents=prompt,
            )
            raw = (response.text or "").strip()
            # Strip markdown fences if model adds them anyway
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
                raw = raw.strip()

            suggestions = json.loads(raw)
            if not isinstance(suggestions, list):
                suggestions = []
            # Sanitize: strings only, max 6
            suggestions = [str(s).strip() for s in suggestions if s][:6]
            return JsonResponse({"suggestions": suggestions})

        except Exception as exc:
            print(f"[WebSearch] suggest error: {exc}")
            return JsonResponse({"suggestions": []})

    # ── Full web search with grounding ────────────────────────────────────────

    def _full_search(self, query: str) -> JsonResponse:
        """
        Run a grounded Gemini web search and return structured results:
            { results: [{title, url, snippet}, ...] }
        """
        try:
            from google.genai import types as genai_types

            client = get_gemini_client()

            response = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=query,
                config=genai_types.GenerateContentConfig(
                    tools=[genai_types.Tool(google_search=genai_types.GoogleSearch())],
                    response_modalities=["TEXT"],
                ),
            )

            # ── Parse grounding metadata for real web results ─────────────────
            results = []
            try:
                meta = response.candidates[0].grounding_metadata
                if meta and meta.grounding_chunks:
                    for chunk in meta.grounding_chunks:
                        web = getattr(chunk, "web", None)
                        if web:
                            results.append({
                                "title":   getattr(web, "title",   "") or "",
                                "url":     getattr(web, "uri",     "") or "",
                                "snippet": getattr(web, "snippet", "") or "",
                            })
            except Exception as meta_exc:
                print(f"[WebSearch] grounding metadata parse error: {meta_exc}")

            # ── Fallback: extract from grounding_supports ─────────────────────
            if not results:
                try:
                    meta = response.candidates[0].grounding_metadata
                    if meta and meta.search_entry_point:
                        # At minimum, return the AI summary
                        pass
                except Exception:
                    pass

            # ── Always include the AI-generated summary text ──────────────────
            summary = ""
            try:
                summary = response.text or ""
            except Exception:
                pass

            return JsonResponse({
                "results": results,
                "summary": summary,
                "query": query,
            })

        except Exception as exc:
            print(f"[WebSearch] full search error: {exc}")
            return JsonResponse({"error": str(exc), "results": [], "summary": ""}, status=500)
