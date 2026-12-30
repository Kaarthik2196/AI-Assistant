"""
services/auth_service.py
─────────────────────────
GoF Pattern: Facade
─────────────────────────
AuthService hides OTP model access and Django's mail API behind a single
cohesive interface.  Views call descriptive methods like send_signup_otp()
instead of manually constructing OTP objects and send_mail() calls.
"""

from django.contrib.auth.models import User
from django.core.mail import send_mail

from api.models import OTP


class AuthService:
    """
    Facade over OTP lifecycle and email delivery.
    All methods are static — no mutable state is held.
    """

    @staticmethod
    def get_user_by_email(email: str) -> User:
        """Raises User.DoesNotExist if the user is not found."""
        return User.objects.get(username=email)

    # ── OTP senders ───────────────────────────────────────────────────────────

    @staticmethod
    def send_signup_otp(user: User, email: str) -> None:
        """Generate a fresh OTP and email it for account verification."""
        otp_obj = OTP.generate_otp(user)
        send_mail(
            subject="Your Verification Code",
            message=(
                f"Your OTP is: {otp_obj.otp}\n"
                "It will expire in 10 minutes."
            ),
            from_email="noreply@antigravity.test",
            recipient_list=[email],
            fail_silently=False,
        )

    @staticmethod
    def send_password_reset_otp(user: User, email: str) -> None:
        """Generate a fresh OTP and email it for password reset."""
        otp_record = OTP.generate_otp(user)
        send_mail(
            subject="Password Reset Code",
            message=(
                f"Your password reset OTP is: {otp_record.otp}\n"
                "It will expire in 10 minutes.\n\n"
                "If you did not request this, ignore this email."
            ),
            from_email="noreply@aiassistant.com",
            recipient_list=[email],
            fail_silently=False,
        )

    @staticmethod
    def send_email_update_otp(user: User, new_email: str) -> None:
        """Generate a fresh OTP and send it to the *new* email address."""
        otp_record = OTP.generate_otp(user)
        send_mail(
            subject="Your Email Update Verification Code",
            message=(
                f"Your verification code to update your email is: {otp_record.otp}"
            ),
            from_email="noreply@aiassistant.com",
            recipient_list=[new_email],
            fail_silently=False,
        )

    # ── OTP verification helpers ──────────────────────────────────────────────

    @staticmethod
    def find_otp(user: User, otp_code: str) -> OTP | None:
        """Return the OTP record matching *otp_code* for *user*, or None."""
        return OTP.objects.filter(user=user, otp=otp_code).first()

    @staticmethod
    def get_otp(user: User, otp_code: str) -> OTP:
        """
        Return the OTP record or raise OTP.DoesNotExist.
        Use when you need to distinguish 'not found' from 'expired'.
        """
        return OTP.objects.get(user=user, otp=otp_code)
