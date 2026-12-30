"""
api/urls.py — Payment Service
"""

from django.urls import path
from api.views.base import as_csrf_exempt_view
from api.views.payment_views import (
    ChargePaymentView,
    CreateOrderView,
    PaymentHistoryView,
    TokenizeCardView,
    VerifyPaymentView,
)

urlpatterns = [
    path("create-order/",      as_csrf_exempt_view(CreateOrderView),   name="create_order"),
    path("verify-payment/",    as_csrf_exempt_view(VerifyPaymentView),  name="verify_payment"),
    path("payments/tokenize/", as_csrf_exempt_view(TokenizeCardView),   name="tokenize_card"),
    path("payments/charge/",   as_csrf_exempt_view(ChargePaymentView),  name="charge_payment"),
    path("payments/history/",  as_csrf_exempt_view(PaymentHistoryView), name="payment_history"),
]
