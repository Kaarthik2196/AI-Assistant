from django.db import models
from django.contrib.auth.models import User
import secrets
from django.utils import timezone
from datetime import timedelta
import uuid
import base64

class OTPVerification(models.fields.Field):
    # Just a placeholder, we use class OTP below
    pass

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
        otp_code = ''.join([str(secrets.randbelow(10)) for _ in range(6)])
        return cls.objects.create(user=user, otp=otp_code)

class UserQuota(models.Model):
    class Tier(models.TextChoices):
        FREE = 'FREE', 'Free Tier'
        PERSONAL_STANDARD = 'PERSONAL_STANDARD', 'Personal Standard'
        PERSONAL_PRO = 'PERSONAL_PRO', 'Personal Pro'
        EDUCATION_STUDENT = 'EDUCATION_STUDENT', 'Education Student'
        EDUCATION_RESEARCH = 'EDUCATION_RESEARCH', 'Education Research'
        ENTERPRISE_TEAM = 'ENTERPRISE_TEAM', 'Enterprise Team'
        ENTERPRISE_CUSTOM = 'ENTERPRISE_CUSTOM', 'Enterprise Custom'

    class BillingCycle(models.TextChoices):
        MONTHLY = 'MONTHLY', 'Monthly'
        ANNUAL = 'ANNUAL', 'Annual'

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='quota')
    available_credits = models.DecimalField(max_digits=12, decimal_places=4, default=200.0000)
    tier = models.CharField(max_length=50, choices=Tier.choices, default=Tier.FREE)
    billing_cycle = models.CharField(max_length=20, choices=BillingCycle.choices, default=BillingCycle.MONTHLY)
    seats = models.IntegerField(default=1)
    # Tracks when the current paid billing period expires.
    # NULL → user is on FREE tier (no paid period to expire).
    # Populated by QuotaService.apply_plan_to_quota() at checkout.
    # Read by the `expire_subscriptions` management command nightly.
    subscription_expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class PaymentMethod(models.Model):
    class MethodType(models.TextChoices):
        CARD = 'CARD', 'Credit/Debit Card'
        UPI = 'UPI', 'UPI'
        NETBANKING = 'NETBANKING', 'Netbanking'

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    method_type = models.CharField(max_length=20, choices=MethodType.choices, default=MethodType.CARD)
    card_last_four = models.CharField(max_length=4, null=True, blank=True)
    card_brand = models.CharField(max_length=50, null=True, blank=True)
    identifier = models.CharField(max_length=100, null=True, blank=True) # E.g., user@upi or HDFC Bank
    encrypted_data = models.TextField() # Represents our secure token vault payload
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Transaction(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        AUTHORIZED = 'AUTHORIZED', 'Authorized'
        CAPTURED = 'CAPTURED', 'Captured'
        FAILED = 'FAILED', 'Failed'
        REFUNDED = 'REFUNDED', 'Refunded'

    transaction_id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='USD')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    payment_method = models.ForeignKey(PaymentMethod, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class Ledger(models.Model):
    class EntryType(models.TextChoices):
        DEBIT = 'DEBIT', 'Debit'
        CREDIT = 'CREDIT', 'Credit'

    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE)
    entry_type = models.CharField(max_length=10, choices=EntryType.choices)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)


class UserConnector(models.Model):
    """
    Persists a user's MCP connector connection, including OAuth tokens.

    Tokens are base64-encoded before storage (lightweight obfuscation for dev).
    For production, replace with Fernet/django-encrypted-fields.
    """

    class Status(models.TextChoices):
        CONNECTED    = 'connected',    'Connected'
        DISCONNECTED = 'disconnected', 'Disconnected'

    user           = models.ForeignKey(User, on_delete=models.CASCADE, related_name='connectors')
    connector_id   = models.CharField(max_length=64)    # e.g. 'gmail', 'github'
    connector_name = models.CharField(max_length=128)
    status         = models.CharField(max_length=20, choices=Status.choices, default=Status.CONNECTED)
    access_token   = models.TextField(blank=True)       # base64-encoded
    refresh_token  = models.TextField(blank=True)       # base64-encoded
    token_expires_at = models.DateTimeField(null=True, blank=True)
    scopes         = models.TextField(blank=True)       # space-separated scope list
    metadata       = models.JSONField(default=dict, blank=True)  # provider-specific extras
    connected_at   = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'connector_id')
        ordering = ['-connected_at']

    # ── Token helpers ──────────────────────────────────────────────────────────

    @staticmethod
    def _encode(token: str) -> str:
        return base64.b64encode(token.encode()).decode() if token else ''

    @staticmethod
    def _decode(encoded: str) -> str:
        try:
            return base64.b64decode(encoded.encode()).decode() if encoded else ''
        except Exception:
            return encoded  # Already plain (legacy rows)

    def set_tokens(self, access_token: str, refresh_token: str = '', expires_in: int = 3600, scopes: str = ''):
        self.access_token    = self._encode(access_token)
        self.refresh_token   = self._encode(refresh_token)
        self.token_expires_at = timezone.now() + timedelta(seconds=expires_in)
        self.scopes          = scopes

    def get_access_token(self) -> str:
        return self._decode(self.access_token)

    def get_refresh_token(self) -> str:
        return self._decode(self.refresh_token)

    def is_token_expired(self) -> bool:
        if not self.token_expires_at:
            return False
        return timezone.now() >= self.token_expires_at - timedelta(minutes=5)

    def __str__(self):
        return f"{self.user.username} → {self.connector_id} ({self.status})"
