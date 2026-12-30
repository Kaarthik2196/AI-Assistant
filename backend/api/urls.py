"""
api/urls.py
────────────
URL patterns — all paths are unchanged from the original.
Imports now come from the organised views package instead of the monolithic views.py.
"""

from django.urls import path

from api.views.base import as_csrf_exempt_view
from api.views.auth_views import (
    ForgotPasswordView,
    GenerateEmailUpdateOTPView,
    GoogleAuthView,
    ResetPasswordView,
    SignInView,
    SignUpView,
    UpdateEmailView,
    VerifyOTPView,
)
from api.views.chat_views import ChatHistoryView, ChatView, TransliterateSpeechView
from api.views.search_views import WebSearchView
from api.views.payment_views import (
    ChargePaymentView,
    CreateOrderView,
    PaymentHistoryView,
    TokenizeCardView,
    VerifyPaymentView,
)
from api.views.research_views import DeepResearchView, GetQuotaView
from api.views.connector_views import (
    ConnectorsView,
    UserConnectorsView,
    ConnectorToggleView,
    OAuthInitView,
    oauth_callback,
)

urlpatterns = [
    # ── Chat ──────────────────────────────────────────────────────────────────
    path("chat/",          as_csrf_exempt_view(ChatView),                 name="chat"),
    path("chat-history/",  as_csrf_exempt_view(ChatHistoryView),          name="get_chat_history"),
    path("search/",        as_csrf_exempt_view(WebSearchView),            name="web_search"),
    path("transliterate/", as_csrf_exempt_view(TransliterateSpeechView),  name="transliterate"),

    # ── Auth ──────────────────────────────────────────────────────────────────
    path("signup/",                     as_csrf_exempt_view(SignUpView),                  name="signup"),
    path("verify-otp/",                 as_csrf_exempt_view(VerifyOTPView),               name="verify_otp"),
    path("signin/",                     as_csrf_exempt_view(SignInView),                  name="signin"),
    path("google-auth/",                as_csrf_exempt_view(GoogleAuthView),              name="google_auth"),
    path("forgot-password/",            as_csrf_exempt_view(ForgotPasswordView),          name="forgot_password"),
    path("reset-password/",             as_csrf_exempt_view(ResetPasswordView),           name="reset_password"),
    path("generate-email-update-otp/",  as_csrf_exempt_view(GenerateEmailUpdateOTPView),  name="generate_email_update_otp"),
    path("update-email/",               as_csrf_exempt_view(UpdateEmailView),             name="update_email"),

    # ── Payments ──────────────────────────────────────────────────────────────
    path("create-order/",     as_csrf_exempt_view(CreateOrderView),   name="create_order"),
    path("verify-payment/",   as_csrf_exempt_view(VerifyPaymentView), name="verify_payment"),
    path("payments/tokenize/", as_csrf_exempt_view(TokenizeCardView),  name="tokenize_card"),
    path("payments/charge/",   as_csrf_exempt_view(ChargePaymentView), name="charge_payment"),
    path("payments/history/",  as_csrf_exempt_view(PaymentHistoryView), name="payment_history"),

    # ── Research & Quota ──────────────────────────────────────────────────────
    path("deep-research/", as_csrf_exempt_view(DeepResearchView), name="deep_research"),
    path("quota/",         as_csrf_exempt_view(GetQuotaView),      name="get_quota"),

    # ── MCP Connectors ────────────────────────────────────────────────────────
    path("connectors/",               as_csrf_exempt_view(ConnectorsView),       name="connectors"),
    path("connectors/user/",          as_csrf_exempt_view(UserConnectorsView),   name="user_connectors"),
    path("connectors/toggle/",        as_csrf_exempt_view(ConnectorToggleView),  name="connector_toggle"),
    path("connectors/oauth/init/",    as_csrf_exempt_view(OAuthInitView),        name="oauth_init"),
    path("connectors/oauth/callback/", oauth_callback,                           name="oauth_callback"),
]

