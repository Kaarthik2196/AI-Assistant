from django.db import models
from django.contrib.auth.models import User
import secrets
from django.utils import timezone
from datetime import timedelta


class OTP(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_valid(self):
        # OTP is valid for 10 minutes
        return timezone.now() < self.created_at + timedelta(minutes=10)

    @classmethod
    def generate_otp(cls, user):
        # Delete old OTPs for this user
        cls.objects.filter(user=user).delete()
        otp_code = "".join([str(secrets.randbelow(10)) for _ in range(6)])
        return cls.objects.create(user=user, otp=otp_code)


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
