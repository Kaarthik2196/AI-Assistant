"""
services/quota_service.py — GoF: Facade
Copied from monolith. Unchanged.
"""

from datetime import date
from decimal import Decimal

from api.infrastructure.clients import get_redis_client
from api.models import UserQuota

DEEP_RESEARCH_DAILY_LIMIT: int = 1

DEEP_RESEARCH_UNLIMITED_TIERS: frozenset = frozenset({
    UserQuota.Tier.PERSONAL_PRO,
    UserQuota.Tier.EDUCATION_RESEARCH,
    UserQuota.Tier.ENTERPRISE_TEAM,
    UserQuota.Tier.ENTERPRISE_CUSTOM,
})


class QuotaService:
    def __init__(self) -> None:
        self._redis = get_redis_client()

    def get_or_create(self, user) -> UserQuota:
        quota, _ = UserQuota.objects.get_or_create(user=user)
        return quota

    def has_credits(self, quota: UserQuota) -> bool:
        return quota.available_credits > Decimal("0.0")

    def deduct_cost(self, quota: UserQuota, cost: float) -> None:
        quota.available_credits -= Decimal(str(cost)) / Decimal("0.001")
        quota.save()

    def is_deep_research_unlimited(self, quota: UserQuota) -> bool:
        return quota.tier in DEEP_RESEARCH_UNLIMITED_TIERS

    def apply_plan_to_quota(self, quota, plan, tier, billing_cycle, seats) -> None:
        quota.tier = tier
        quota.billing_cycle = billing_cycle
        quota.seats = seats
        quota.available_credits = plan["quota"] * seats if plan["is_per_seat"] else plan["quota"]
        quota.save()
