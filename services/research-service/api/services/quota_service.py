"""
services/quota_service.py — GoF: Facade. Copied from monolith.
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

    def is_deep_research_unlimited(self, quota: UserQuota) -> bool:
        return quota.tier in DEEP_RESEARCH_UNLIMITED_TIERS

    def check_deep_research_rate_limit(self, user_email: str) -> tuple[bool, int, str]:
        today_str = date.today().isoformat()
        redis_key = f"dr_daily:{user_email}:{today_str}"
        try:
            queries_used = int(self._redis.get(redis_key) or 0)
            return queries_used < DEEP_RESEARCH_DAILY_LIMIT, queries_used, redis_key
        except Exception:
            return True, 0, redis_key

    def increment_deep_research_counter(self, redis_key: str) -> int:
        try:
            new_count = self._redis.incr(redis_key)
            self._redis.expire(redis_key, 86400)
            return new_count
        except Exception:
            return 1
