"""
services/subscription_expiry_service.py
────────────────────────────────────────
GoF Pattern: Facade
────────────────────────────────────────
SubscriptionExpiryService encapsulates the full "find expired subscriptions
and downgrade them" workflow.  It is the single entry-point called by the
`expire_subscriptions` management command (and any future scheduler).

Downgrade conditions (ALL must be true to downgrade a user):
  1. UserQuota.tier is NOT FREE.
  2. UserQuota.subscription_expires_at is in the past (the billing period ended).
  3. No CAPTURED Transaction exists for the user AFTER subscription_expires_at
     (i.e. no renewal payment was received for the new period).

Deliberately keeps zero business logic inside the management command, following
the same thin-command / fat-service convention used throughout this project.
"""

from django.utils import timezone

from api.models import Transaction, UserQuota
from api.services.quota_service import QuotaService


class SubscriptionExpiryService:
    """
    Facade: nightly sweep that downgrades lapsed paid subscriptions to FREE.

    Usage (called by the management command)::

        service = SubscriptionExpiryService()
        downgraded_users = service.run()
    """

    def __init__(self) -> None:
        self._quota_svc = QuotaService()

    def run(self) -> list[str]:
        """
        Execute one expiry sweep across all non-FREE quota records.

        Returns:
            A list of usernames that were downgraded this run (for logging).
        """
        now = timezone.now()
        downgraded: list[str] = []

        # ── 1. Find all non-FREE users whose billing period has ended ─────────
        expired_quotas = UserQuota.objects.filter(
            subscription_expires_at__lte=now,
        ).exclude(
            tier=UserQuota.Tier.FREE,
        ).select_related("user")

        for quota in expired_quotas:
            # ── 2. Check for a renewal CAPTURED transaction ───────────────────
            # A renewal transaction must have been captured AFTER the period
            # end date (subscription_expires_at).  If one exists, the user
            # has already paid for the next cycle — do not downgrade.
            has_renewal = Transaction.objects.filter(
                user=quota.user,
                status=Transaction.Status.CAPTURED,
                created_at__gt=quota.subscription_expires_at,
            ).exists()

            if has_renewal:
                # Paid for next cycle — skip downgrade, leave quota untouched.
                continue

            # ── 3. Downgrade to FREE via the QuotaService Facade ─────────────
            username = quota.user.username
            print(
                f"[SubscriptionExpiryService] Downgrading '{username}' "
                f"(was {quota.tier}, expired {quota.subscription_expires_at}) -> FREE"
            )
            self._quota_svc.downgrade_to_free(quota)
            downgraded.append(username)

        return downgraded
