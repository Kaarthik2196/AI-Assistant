"""
api/urls.py — Auth Service
Only auth-related URL patterns are served here.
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

urlpatterns = [
    path("signup/",                    as_csrf_exempt_view(SignUpView),                 name="signup"),
    path("verify-otp/",                as_csrf_exempt_view(VerifyOTPView),              name="verify_otp"),
    path("signin/",                    as_csrf_exempt_view(SignInView),                 name="signin"),
    path("google-auth/",               as_csrf_exempt_view(GoogleAuthView),             name="google_auth"),
    path("forgot-password/",           as_csrf_exempt_view(ForgotPasswordView),         name="forgot_password"),
    path("reset-password/",            as_csrf_exempt_view(ResetPasswordView),          name="reset_password"),
    path("generate-email-update-otp/", as_csrf_exempt_view(GenerateEmailUpdateOTPView), name="generate_email_update_otp"),
    path("update-email/",              as_csrf_exempt_view(UpdateEmailView),            name="update_email"),
]
