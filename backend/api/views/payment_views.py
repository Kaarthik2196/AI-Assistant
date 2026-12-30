"""
views/payment_views.py
───────────────────────
Thin HTTP layer for payment endpoints.
Delegates tokenization, transaction, and order logic to PaymentService and
QuotaService (Facades).
"""

import razorpay
from django.contrib.auth.models import User
from django.http import JsonResponse

from api.infrastructure.clients import get_razorpay_client, get_razorpay_key_id
from api.models import PaymentMethod, Transaction
from api.services.payment_service import PaymentService
from api.services.quota_service import QuotaService
from .base import BaseView


class TokenizeCardView(BaseView):
    """POST /api/payments/tokenize/ — Tokenize a card, UPI, or net-banking method."""

    def __init__(self) -> None:
        self._payment = PaymentService()

    def process(self, request, data, files) -> JsonResponse:
        email: str = data.get("email", "")
        method_type: str = data.get("method_type", "CARD")

        if not email:
            return JsonResponse({"error": "Email required"}, status=400)

        try:
            user = User.objects.get(username=email)
        except User.DoesNotExist:
            return JsonResponse({"error": "User not found"}, status=404)

        try:
            tokenizers = {
                "CARD":       self._payment.tokenize_card,
                "UPI":        self._payment.tokenize_upi,
                "NETBANKING": self._payment.tokenize_netbanking,
            }
            tokenize_fn = tokenizers.get(method_type)
            if not tokenize_fn:
                return JsonResponse({"error": "Invalid method type"}, status=400)

            pm = tokenize_fn(user, data)
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=400)

        return JsonResponse({
            "message": "Payment method tokenized successfully",
            "payment_method_id": pm.id,
            "identifier": pm.identifier,
        })


class ChargePaymentView(BaseView):
    """POST /api/payments/charge/ — Subscribe to a plan and process payment."""

    def __init__(self) -> None:
        self._payment = PaymentService()
        self._quota = QuotaService()

    def process(self, request, data, files) -> JsonResponse:
        email: str = data.get("email", "")
        amount = data.get("amount")
        payment_method_id = data.get("payment_method_id")
        tier: str = data.get("tier", "")
        billing_cycle: str = data.get("billing_cycle", "")
        seats: int = int(data.get("seats", 1))

        if not all([email, amount]):
            return JsonResponse({"error": "Missing required fields"}, status=400)
        if not tier or not billing_cycle:
            return JsonResponse(
                {"error": "Subscription tier and billing cycle are required"}, status=400
            )

        try:
            user = User.objects.get(username=email)
        except User.DoesNotExist:
            return JsonResponse({"error": "User not found"}, status=404)

        plan = self._payment.get_plan(tier)
        if not plan:
            return JsonResponse({"error": f"Invalid tier: {tier}"}, status=400)

        # Resolve payment method — required only for paid plans
        pm = None
        if float(amount) > 0.00:
            if not payment_method_id:
                return JsonResponse(
                    {"error": "Payment method is required for paid plans"}, status=400
                )
            try:
                pm = PaymentMethod.objects.get(id=payment_method_id, user=user)
            except PaymentMethod.DoesNotExist:
                return JsonResponse({"error": "Invalid payment method"}, status=404)

        error_msg = self._payment.validate_amount(
            tier, billing_cycle, float(amount), seats
        )
        if error_msg:
            return JsonResponse({"error": error_msg}, status=400)

        try:
            txn = self._payment.create_and_process_transaction(user, pm, amount)
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=400)

        quota = self._quota.get_or_create(user)
        self._quota.apply_plan_to_quota(quota, plan, tier, billing_cycle, seats)

        return JsonResponse({
            "message": "Payment processed successfully",
            "transaction_id": str(txn.transaction_id),
            "status": txn.status,
        })


class PaymentHistoryView(BaseView):
    """GET /api/payments/history/?email=<user_email>"""

    allowed_method = "GET"

    def process(self, request, data, files) -> JsonResponse:
        email: str = data.get("email", "")
        if not email:
            return JsonResponse({"error": "Email is required"}, status=400)

        try:
            user = User.objects.get(username=email)
        except User.DoesNotExist:
            return JsonResponse({"error": "User not found"}, status=404)

        transactions = Transaction.objects.filter(user=user).order_by("-created_at")
        history = [
            {
                "id": str(txn.transaction_id),
                "amount": float(txn.amount),
                "currency": txn.currency,
                "status": txn.status,
                "date": txn.created_at.isoformat(),
                "method": (
                    txn.payment_method.identifier
                    if txn.payment_method
                    else "Unknown"
                ),
            }
            for txn in transactions
        ]
        return JsonResponse({"transactions": history})


class CreateOrderView(BaseView):
    """POST /api/create-order/ — Create a Razorpay order (or mock)."""

    def __init__(self) -> None:
        self._razorpay = get_razorpay_client()
        self._key_id = get_razorpay_key_id()

    def process(self, request, data, files) -> JsonResponse:
        amount = data.get("amount")
        currency: str = data.get("currency", "INR")

        if not amount:
            return JsonResponse({"error": "Amount is required"}, status=400)

        order_amount = int(amount) * 100  # Razorpay expects paise

        if not self._razorpay or self._key_id == "your_razorpay_key_id":
            return JsonResponse({
                "id": "order_dummy_12345",
                "amount": order_amount,
                "currency": currency,
                "status": "created",
            })

        order = self._razorpay.order.create(data={
            "amount": order_amount,
            "currency": currency,
            "payment_capture": 1,
        })
        return JsonResponse(order)


class VerifyPaymentView(BaseView):
    """POST /api/verify-payment/ — Verify Razorpay payment signature."""

    def __init__(self) -> None:
        self._razorpay = get_razorpay_client()
        self._key_id = get_razorpay_key_id()

    def process(self, request, data, files) -> JsonResponse:
        if not self._razorpay or self._key_id == "your_razorpay_key_id":
            return JsonResponse({
                "status": "success",
                "message": "Payment verified successfully (Mock)",
            })

        params_dict = {
            "razorpay_order_id":   data.get("razorpay_order_id"),
            "razorpay_payment_id": data.get("razorpay_payment_id"),
            "razorpay_signature":  data.get("razorpay_signature"),
        }
        try:
            self._razorpay.utility.verify_payment_signature(params_dict)
            return JsonResponse({
                "status": "success",
                "message": "Payment verified successfully",
            })
        except razorpay.errors.SignatureVerificationError:
            return JsonResponse(
                {"status": "failure", "error": "Signature verification failed"},
                status=400,
            )
