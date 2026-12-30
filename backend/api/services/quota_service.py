"""
services/quota_service.py
─────────────────────────
GoF Pattern: Facade
─────────────────────────
QuotaService hides UserQuota model access and Redis-based rate limiting behind
a single, cohesive interface.  All credit-deduction arithmetic and daily-limit
logic lives here so views stay thin and easy to test.
"""

from datetime import date
from decimal import Decimal

from dateutil.relativedelta import relativedelta
from django.utils import timezone

from api.infrastructure.clients import get_redis_client
from api.models import UserQuota
from api.services.payment_service import PLANS

# ── Deep-research access constants ────────────────────────────────────────────
DEEP_RESEARCH_DAILY_LIMIT: int = 1

DEEP_RESEARCH_UNLIMITED_TIERS: frozenset = frozenset({
    UserQuota.Tier.PERSONAL_PRO,
    UserQuota.Tier.EDUCATION_RESEARCH,
    UserQuota.Tier.ENTERPRISE_TEAM,
    UserQuota.Tier.ENTERPRISE_CUSTOM,
})


class QuotaService:
    """
    Facade over UserQuota and Redis-based rate limiting.

    Responsibilities:
    • Retrieve or create a quota record for a user.
    • Check and deduct AI-call credits.
    • Enforce the deep-research daily rate limit via Redis counters.
    • Apply subscription plan changes to the quota record.
    """

    def __init__(self) -> None:
        self._redis = get_redis_client()

    # ── Quota record access ───────────────────────────────────────────────────

    def get_or_create(self, user) -> UserQuota:
        quota, _ = UserQuota.objects.get_or_create(user=user)
        return quota

    def has_credits(self, quota: UserQuota) -> bool:
        return quota.available_credits > Decimal("0.0")

    def deduct_cost(self, quota: UserQuota, cost: float) -> None:
        """Deduct *cost* (in USD) from the user's available credits."""
        quota.available_credits -= Decimal(str(cost)) / Decimal("0.001")
        quota.save()

    # ── Deep-research rate limiting ───────────────────────────────────────────

    def is_deep_research_unlimited(self, quota: UserQuota) -> bool:
        return quota.tier in DEEP_RESEARCH_UNLIMITED_TIERS

    def check_deep_research_rate_limit(
        self, user_email: str
    ) -> tuple[bool, int, str]:
        """
        Check whether the user may perform a deep-research query today.

        Returns:
            (allowed, queries_used_today, redis_key)
            allowed=True  → proceed.
            allowed=False → limit reached.
        """
        today_str = date.today().isoformat()
        redis_key = f"dr_daily:{user_email}:{today_str}"
        try:
            queries_used = int(self._redis.get(redis_key) or 0)
            return queries_used < DEEP_RESEARCH_DAILY_LIMIT, queries_used, redis_key
        except Exception as exc:
            print(f"Redis rate limit check error: {exc}")
            return True, 0, redis_key  # Fail open if Redis is unavailable

    def increment_deep_research_counter(self, redis_key: str) -> int:
        """Increment the daily counter and return the new count."""
        try:
            new_count = self._redis.incr(redis_key)
            self._redis.expire(redis_key, 86400)  # 24-hour TTL
            return new_count
        except Exception as exc:
            print(f"Redis increment error: {exc}")
            return 1

    # ── Subscription plan application ─────────────────────────────────────────

    def apply_plan_to_quota(
        self,
        quota: UserQuota,
        plan: dict,
        tier: str,
        billing_cycle: str,
        seats: int,
    ) -> None:
        """
        Update the quota record to reflect a new subscription plan.

        Also stamps *subscription_expires_at* so the nightly expiry sweep
        knows exactly when this billing period ends without a renewal.
        """
        quota.tier = tier
        quota.billing_cycle = billing_cycle
        quota.seats = seats
        quota.available_credits = (
            plan["quota"] * seats if plan["is_per_seat"] else plan["quota"]
        )
        # Set expiry: +1 month for MONTHLY, +12 months for ANNUAL.
        # relativedelta handles month-end edge cases (e.g. Jan 31 → Feb 28).
        delta = (
            relativedelta(months=12)
            if billing_cycle == "ANNUAL"
            else relativedelta(months=1)
        )
        quota.subscription_expires_at = timezone.now() + delta
        quota.save()

    def downgrade_to_free(self, quota: UserQuota) -> None:
        """
        Reset a user's quota to the FREE tier.

        This is the single Facade point for the expiry management command
        (and any other caller) to perform a Free Tier downgrade.  Keeps
        the mutation logic in one place, consistent with the Facade pattern.
        """
        free_plan = PLANS["FREE"]
        quota.tier = UserQuota.Tier.FREE
        quota.billing_cycle = UserQuota.BillingCycle.MONTHLY
        quota.seats = 1
        # Restore to the FREE plan's base credit quota.
        quota.available_credits = Decimal(str(free_plan["quota"]))
        # Clear the expiry — FREE tier has no paid period to expire.
        quota.subscription_expires_at = None
        quota.save()
