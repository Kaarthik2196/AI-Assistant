"""
core/urls.py — API Gateway URL Routing
─────────────────────────────────────────
Maps every frontend-facing URL to the appropriate downstream microservice.
The frontend (React) doesn't need any changes — it keeps calling /api/... on
port 8000, and the gateway transparently proxies each call.

Route → Service mapping:
  /api/signup/                    → auth-service  :8001
  /api/verify-otp/                → auth-service  :8001
  /api/signin/                    → auth-service  :8001
  /api/forgot-password/           → auth-service  :8001
  /api/reset-password/            → auth-service  :8001
  /api/generate-email-update-otp/ → auth-service  :8001
  /api/update-email/              → auth-service  :8001
  /api/chat/                      → chat-service  :8002
  /api/chat-history/              → chat-service  :8002
  /api/create-order/              → payment-service :8003
  /api/verify-payment/            → payment-service :8003
  /api/payments/tokenize/         → payment-service :8003
  /api/payments/charge/           → payment-service :8003
  /api/payments/history/          → payment-service :8003
  /api/deep-research/             → research-service :8004
  /api/quota/                     → research-service :8004
"""

from django.conf import settings
from django.urls import path

from gateway.proxy import proxy_to

AUTH     = settings.AUTH_SERVICE_URL
CHAT     = settings.CHAT_SERVICE_URL
PAYMENT  = settings.PAYMENT_SERVICE_URL
RESEARCH = settings.RESEARCH_SERVICE_URL

urlpatterns = [
    # ── Auth Service ────────────────────────────────────────────────────────
    path("api/signup/",                    proxy_to(AUTH, "api/signup/"),                    name="gw_signup"),
    path("api/verify-otp/",                proxy_to(AUTH, "api/verify-otp/"),                name="gw_verify_otp"),
    path("api/signin/",                    proxy_to(AUTH, "api/signin/"),                    name="gw_signin"),
    path("api/google-auth/",               proxy_to(AUTH, "api/google-auth/"),               name="gw_google_auth"),
    path("api/forgot-password/",           proxy_to(AUTH, "api/forgot-password/"),           name="gw_forgot_password"),
    path("api/reset-password/",            proxy_to(AUTH, "api/reset-password/"),            name="gw_reset_password"),
    path("api/generate-email-update-otp/", proxy_to(AUTH, "api/generate-email-update-otp/"), name="gw_gen_email_otp"),
    path("api/update-email/",              proxy_to(AUTH, "api/update-email/"),              name="gw_update_email"),

    # ── Chat Service ────────────────────────────────────────────────────────
    path("api/chat/",         proxy_to(CHAT, "api/chat/"),         name="gw_chat"),
    path("api/chat-history/", proxy_to(CHAT, "api/chat-history/"), name="gw_chat_history"),
    path("api/search/",       proxy_to(CHAT, "api/search/"),       name="gw_search"),

    # ── Payment Service ─────────────────────────────────────────────────────
    path("api/create-order/",      proxy_to(PAYMENT, "api/create-order/"),      name="gw_create_order"),
    path("api/verify-payment/",    proxy_to(PAYMENT, "api/verify-payment/"),    name="gw_verify_payment"),
    path("api/payments/tokenize/", proxy_to(PAYMENT, "api/payments/tokenize/"), name="gw_tokenize"),
    path("api/payments/charge/",   proxy_to(PAYMENT, "api/payments/charge/"),   name="gw_charge"),
    path("api/payments/history/",  proxy_to(PAYMENT, "api/payments/history/"),  name="gw_payment_history"),

    # ── Research Service ────────────────────────────────────────────────────
    path("api/deep-research/", proxy_to(RESEARCH, "api/deep-research/"), name="gw_deep_research"),
    path("api/quota/",         proxy_to(RESEARCH, "api/quota/"),         name="gw_quota"),
]
