"""
Payment service models.
Owns: PaymentMethod, Transaction, Ledger.
Also reads UserQuota (managed=False, pointing at shared table).
"""

from django.db import models
from django.contrib.auth.models import User
import uuid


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
        managed = False
        db_table = "api_userquota"


class PaymentMethod(models.Model):
    class MethodType(models.TextChoices):
        CARD = "CARD", "Credit/Debit Card"
        UPI = "UPI", "UPI"
        NETBANKING = "NETBANKING", "Netbanking"

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    method_type = models.CharField(max_length=20, choices=MethodType.choices, default=MethodType.CARD)
    card_last_four = models.CharField(max_length=4, null=True, blank=True)
    card_brand = models.CharField(max_length=50, null=True, blank=True)
    identifier = models.CharField(max_length=100, null=True, blank=True)
    encrypted_data = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = "api_paymentmethod"


class Transaction(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        AUTHORIZED = "AUTHORIZED", "Authorized"
        CAPTURED = "CAPTURED", "Captured"
        FAILED = "FAILED", "Failed"
        REFUNDED = "REFUNDED", "Refunded"

    transaction_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default="USD")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    payment_method = models.ForeignKey(PaymentMethod, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = "api_transaction"


class Ledger(models.Model):
    class EntryType(models.TextChoices):
        DEBIT = "DEBIT", "Debit"
        CREDIT = "CREDIT", "Credit"

    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE)
    entry_type = models.CharField(max_length=10, choices=EntryType.choices)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = "api_ledger"
