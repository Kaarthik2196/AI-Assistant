"""
views/research_views.py
────────────────────────
Thin HTTP layer for deep research and quota endpoints.
Delegates pipeline execution to DeepResearchCommand (Command pattern) and
rate-limit checks to QuotaService (Facade).
"""

import time

from django.contrib.auth.models import User
from django.http import JsonResponse

from api.infrastructure.clients import get_gemini_client
from api.research.command import DeepResearchCommand
from api.services.cache_service import CacheService
from api.services.quota_service import DEEP_RESEARCH_DAILY_LIMIT, QuotaService
from .base import BaseView


class DeepResearchView(BaseView):
    """
    POST /api/deep-research/
    Runs the multi-step deep-research pipeline.
    • Unlimited: PERSONAL_PRO, EDUCATION_RESEARCH, ENTERPRISE_TEAM, ENTERPRISE_CUSTOM
    • All other tiers: 1 free query per day (tracked in Redis).
    """

    def __init__(self) -> None:
        self._quota = QuotaService()
        self._cache = CacheService()
        self._command = DeepResearchCommand()

    def process(self, request, data, files) -> JsonResponse:
        query: str = data.get("query", "").strip()
        user_email: str = data.get("user_email", "").strip()

        if not query:
            return JsonResponse({"error": "Research query is required"}, status=400)
        if not user_email:
            return JsonResponse(
                {"error": "Authentication required. Please log in."}, status=401
            )
        if not get_gemini_client():
            return JsonResponse({"error": "AI backend not configured"}, status=500)

        # ── Auth & quota lookup ───────────────────────────────────────────────
        try:
            user = User.objects.get(username=user_email)
        except User.DoesNotExist:
            return JsonResponse({"error": "User not found."}, status=404)

        quota = self._quota.get_or_create(user)
        is_unlimited = self._quota.is_deep_research_unlimited(quota)

        queries_used_today = 0
        queries_remaining = None
        redis_key = None

        # ── Daily rate limit (non-unlimited tiers) ────────────────────────────
        if not is_unlimited:
            allowed, queries_used_today, redis_key = (
                self._quota.check_deep_research_rate_limit(user_email)
            )
            if not allowed:
                return JsonResponse(
                    {
                        "error": (
                            "Daily Deep Research limit reached. Upgrade to Personal Pro, "
                            "Education Pro, or Enterprise for unlimited access."
                        ),
                        "queries_used_today": queries_used_today,
                        "queries_remaining": 0,
                        "daily_limit": DEEP_RESEARCH_DAILY_LIMIT,
                        "upgrade_required": True,
                    },
                    status=429,
                )

        # ── Execute research Command ──────────────────────────────────────────
        start_time = time.time()
        try:
            result = self._command.execute(query)
        except Exception as exc:
            print(f"Deep research pipeline error: {exc}")
            return JsonResponse(
                {"error": f"Research pipeline failed: {exc}"}, status=500
            )
        elapsed_seconds = round(time.time() - start_time, 1)

        # ── Increment daily counter after success ─────────────────────────────
        if not is_unlimited and redis_key:
            new_count = self._quota.increment_deep_research_counter(redis_key)
            queries_used_today = new_count
            queries_remaining = max(0, DEEP_RESEARCH_DAILY_LIMIT - new_count)

        # ── Persist to chat history ───────────────────────────────────────────
        self._cache.store_research(query, result["report"], user_email)

        return JsonResponse({
            "report":            result["report"],
            "sections":          result["sections"],
            "sub_questions":     result["sub_questions"],
            "query":             query,
            "elapsed_seconds":   elapsed_seconds,
            "is_unlimited":      is_unlimited,
            "queries_used_today": queries_used_today if not is_unlimited else None,
            "queries_remaining": queries_remaining,
            "daily_limit":       DEEP_RESEARCH_DAILY_LIMIT if not is_unlimited else None,
        })


class GetQuotaView(BaseView):
    """GET /api/quota/?email=<user_email>"""

    allowed_method = "GET"

    def __init__(self) -> None:
        self._quota = QuotaService()

    def process(self, request, data, files) -> JsonResponse:
        email: str = data.get("email", "")
        if not email:
            return JsonResponse({"error": "Email is required"}, status=400)

        try:
            user = User.objects.get(username=email)
        except User.DoesNotExist:
            return JsonResponse({"error": "User not found"}, status=404)

        quota = self._quota.get_or_create(user)
        return JsonResponse({
            "tier":              quota.tier,
            "tier_display":      quota.get_tier_display(),
            "available_credits": float(quota.available_credits),
            "billing_cycle":     quota.billing_cycle,
            "seats":             quota.seats,
        })
