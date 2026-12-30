"""
services/payment_service.py
───────────────────────────
GoF Pattern: Facade
───────────────────────────
PaymentService centralises the pricing catalogue, amount validation, payment-
method tokenization, transaction creation, and ledger entries.  Views call
high-level methods (tokenize_card, create_and_process_transaction) instead of
reaching into models and payment_utils directly.
"""

from api.models import Ledger, PaymentMethod, Transaction
from api.payment_utils import encrypt_payment_data

# ── Pricing catalogue ─────────────────────────────────────────────────────────
#   Centralised here so it is not duplicated across views.
PLANS: dict = {
    "FREE": {
        "prices": {"MONTHLY": 0.00, "ANNUAL": 0.00},
        "quota": 250,
        "is_per_seat": True,
    },
    "PERSONAL_STANDARD": {
        "prices": {"MONTHLY": 19.99, "ANNUAL": 16.99},
        "quota": 5000,
        "is_per_seat": True,
    },
    "PERSONAL_PRO": {
        "prices": {"MONTHLY": 79.99, "ANNUAL": 69.99},
        "quota": 25000,
        "is_per_seat": True,
    },
    "EDUCATION_STUDENT": {
        "prices": {"MONTHLY": 9.99, "ANNUAL": 8.49},
        "quota": 3000,
        "is_per_seat": True,
    },
    "EDUCATION_RESEARCH": {
        "prices": {"MONTHLY": 59.99, "ANNUAL": None},
        "quota": 20000,
        "is_per_seat": True,
    },
    "ENTERPRISE_TEAM": {
        "prices": {"MONTHLY": 49.99, "ANNUAL": 42.99},
        "quota": 15000,
        "is_per_seat": True,
    },
    "ENTERPRISE_CUSTOM": {
        "prices": {"MONTHLY": 149.00, "ANNUAL": 129.00},
        "quota": 50000,
        "is_per_seat": True,
    },
}


class PaymentService:
    """
    Facade over payment tokenization, transaction creation, and ledger entries.

    Responsibilities:
    • Expose the pricing catalogue (get_plan).
    • Validate submitted amounts against the catalogue (validate_amount).
    • Tokenize card / UPI / net-banking payment methods.
    • Create and capture transactions, recording ledger entries.
    """

    # ── Plan helpers ──────────────────────────────────────────────────────────

    def get_plan(self, tier: str) -> dict | None:
        return PLANS.get(tier)

    def validate_amount(
        self, tier: str, billing_cycle: str, amount: float, seats: int
    ) -> str | None:
        """
        Return an error message string if the amount is invalid, else None.
        """
        if tier == "ENTERPRISE_CUSTOM":
            divisor = seats * 12.0 if billing_cycle == "ANNUAL" else float(seats)
            monthly_rate = amount / divisor
            if monthly_rate < 149.00 - 0.001:
                return "Enterprise Custom requires a minimum of $149.00 per seat per month"
        else:
            plan = PLANS[tier]
            unit_price = plan["prices"].get(billing_cycle)
            if unit_price is None:
                return f"Billing cycle {billing_cycle} not supported for {tier}"
            expected = unit_price * 12 if billing_cycle == "ANNUAL" else unit_price
            if plan["is_per_seat"]:
                expected *= seats
            if abs(amount - float(expected)) > 0.001:
                return (
                    f"Invalid amount {amount} for plan {tier} ({billing_cycle}). "
                    f"Expected {expected}"
                )
        return None

    # ── Tokenization ──────────────────────────────────────────────────────────

    def tokenize_card(self, user, data: dict) -> PaymentMethod:
        card_number = data.get("cardNumber", "").replace(" ", "")
        expiry = data.get("expiry")
        cvc = data.get("cvc")

        if not all([card_number, expiry, cvc]):
            raise ValueError("Missing card details")
        if not (13 <= len(card_number) <= 19):
            raise ValueError("Invalid card number")

        brand = self._detect_card_brand(card_number)
        token = encrypt_payment_data({"number": card_number, "expiry": expiry, "cvc": cvc})

        return PaymentMethod.objects.create(
            user=user,
            method_type=PaymentMethod.MethodType.CARD,
            card_last_four=card_number[-4:],
            card_brand=brand,
            identifier=f"{brand} ****{card_number[-4:]}",
            encrypted_data=token,
        )

    def tokenize_upi(self, user, data: dict) -> PaymentMethod:
        upi_id = data.get("upi_id", "").strip()
        if not upi_id or "@" not in upi_id:
            raise ValueError("Invalid UPI ID")
        token = encrypt_payment_data({"upi_id": upi_id})
        return PaymentMethod.objects.create(
            user=user,
            method_type=PaymentMethod.MethodType.UPI,
            identifier=upi_id,
            encrypted_data=token,
        )

    def tokenize_netbanking(self, user, data: dict) -> PaymentMethod:
        bank_name = data.get("bank_name", "").strip()
        if not bank_name:
            raise ValueError("Bank name required")
        token = encrypt_payment_data({"bank_name": bank_name})
        return PaymentMethod.objects.create(
            user=user,
            method_type=PaymentMethod.MethodType.NETBANKING,
            identifier=bank_name,
            encrypted_data=token,
        )

    # ── Transaction processing ────────────────────────────────────────────────

    def create_and_process_transaction(
        self, user, payment_method: PaymentMethod | None, amount
    ) -> Transaction:
        """
        Create a PENDING transaction, simulate capture, and append a ledger entry.
        Raises ValueError with a human-readable message on decline.
        """
        txn = Transaction.objects.create(
            user=user,
            amount=amount,
            payment_method=payment_method,
            status=Transaction.Status.PENDING,
        )

        # Simulate bank decline for amounts exceeding threshold
        if float(amount) > 10_000:
            txn.status = Transaction.Status.FAILED
            txn.save()
            raise ValueError("Transaction declined by bank")

        txn.status = Transaction.Status.CAPTURED
        txn.save()

        Ledger.objects.create(
            transaction=txn,
            entry_type=Ledger.EntryType.CREDIT,
            amount=amount,
        )
        return txn

    # ── Private helpers ───────────────────────────────────────────────────────

    @staticmethod
    def _detect_card_brand(card_number: str) -> str:
        if card_number.startswith("4"):
            return "Visa"
        if card_number.startswith(("51", "52", "53", "54", "55")):
            return "Mastercard"
        if card_number.startswith(("34", "37")):
            return "Amex"
        return "Unknown"
