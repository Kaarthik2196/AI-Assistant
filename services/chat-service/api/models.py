"""
Chat service models — only UserQuota is needed (read/write for credit deduction).
All other models (OTP, PaymentMethod, Transaction, Ledger) belong to their respective services.
"""

from django.db import models
from django.contrib.auth.models import User


class UserQuota(models.Model):
    class Tier(models.TextChoices):
        FREE = "FREE", "Free Tier"
        PERSONAL_STANDARD = "PERSONAL_STANDARD", "Personal Standard"
        PERSONAL_PRO = "PERSONAL_PRO", "Personal Pro"
        EDUCATION_STUDENT = "EDUCATION_STUDENT", "Education Student"
        EDUCATION_RESEARCH = "EDUCATION_RESEARCH", "Education Research"
        ENTERPRISE_TEAM = "ENTERPRISE_TEAM", "Enterprise Team"
        ENTERPRISE_CUSTOM = "ENTERPRISE_CUSTOM", "Enterprise Custom"

    class BillingCycle(models.TextChoices):
        MONTHLY = "MONTHLY", "Monthly"
        ANNUAL = "ANNUAL", "Annual"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="quota")
    available_credits = models.DecimalField(max_digits=12, decimal_places=4, default=200.0000)
    tier = models.CharField(max_length=50, choices=Tier.choices, default=Tier.FREE)
    billing_cycle = models.CharField(max_length=20, choices=BillingCycle.choices, default=BillingCycle.MONTHLY)
    seats = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # This model maps to the existing shared DB table — no new migrations needed.
        managed = False
        db_table = "api_userquota"
