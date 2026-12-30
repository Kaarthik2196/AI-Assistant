"""
views/auth_views.py
────────────────────
Thin HTTP layer for authentication endpoints.
All OTP/email logic is delegated to AuthService (Facade).
Copied from monolith. Unchanged.
"""

from django.contrib.auth import authenticate, login
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User
from django.http import JsonResponse

from api.models import OTP
from api.services.auth_service import AuthService
from .base import BaseView


class SignUpView(BaseView):
    """POST /api/signup/ — Create an inactive user and send OTP."""

    def process(self, request, data, files) -> JsonResponse:
        email: str = data.get("email", "")
        password: str = data.get("password", "")
        name: str = data.get("name", "")

        if not email or not password:
            return JsonResponse(
                {"error": "Email and password are required"}, status=400
            )
        if User.objects.filter(username=email).exists():
            return JsonResponse(
                {"error": "User with this email already exists"}, status=400
            )

        user = User.objects.create(
            username=email,
            email=email,
            password=make_password(password),
            first_name=name,
            is_active=False,
        )
        AuthService.send_signup_otp(user, email)
        return JsonResponse(
            {"message": "User created. Please check your email for OTP verification."}
        )


class VerifyOTPView(BaseView):
    """POST /api/verify-otp/ — Activate user account via OTP."""

    def process(self, request, data, files) -> JsonResponse:
        email: str = data.get("email", "")
        otp_code: str = data.get("otp", "")

        if not email or not otp_code:
            return JsonResponse(
                {"error": "Email and OTP are required"}, status=400
            )

        try:
            user = User.objects.get(username=email)
        except User.DoesNotExist:
            return JsonResponse({"error": "User not found"}, status=404)

        if user.is_active:
            return JsonResponse({"message": "User is already verified"}, status=200)

        try:
            otp_obj = OTP.objects.get(user=user, otp=otp_code)
        except OTP.DoesNotExist:
            return JsonResponse({"error": "Invalid OTP"}, status=400)

        if not otp_obj.is_valid():
            return JsonResponse({"error": "OTP has expired"}, status=400)

        user.is_active = True
        user.save()
        otp_obj.delete()
        return JsonResponse({"message": "User verified successfully"})


class SignInView(BaseView):
    """POST /api/signin/ — Authenticate and log in a user."""

    def process(self, request, data, files) -> JsonResponse:
        email: str = data.get("email", "")
        password: str = data.get("password", "")

        if not email or not password:
            return JsonResponse(
                {"error": "Email and password are required"}, status=400
            )

        user = authenticate(request, username=email, password=password)
        if user is not None:
            if not user.is_active:
                return JsonResponse(
                    {"error": "Please verify your email via OTP before signing in."},
                    status=403,
                )
            login(request, user)
            return JsonResponse({
                "message": "Signed in successfully",
                "user": {"email": user.email, "name": user.first_name},
            })
        return JsonResponse({"error": "Invalid credentials"}, status=401)


class GoogleAuthView(BaseView):
    """POST /api/google-auth/ — Authenticate or register a user via Google OAuth."""

    def process(self, request, data, files) -> JsonResponse:
        email: str = (data.get("email") or "").strip()
        name: str = (data.get("name") or "").strip()
        password: str = (data.get("password") or "").strip()

        if not email:
            return JsonResponse({"error": "Email is required"}, status=400)

        user_exists = User.objects.filter(username=email).exists()

        if user_exists:
            user = User.objects.get(username=email)
            has_custom_password = user.has_usable_password()
            if password:
                user.set_password(password)
                user.save()
                has_custom_password = True
            if not user.is_active:
                user.is_active = True
                user.save()
            if name and not user.first_name:
                user.first_name = name
                user.save()

            login(request, user)
            return JsonResponse({
                "message": "Google authentication successful",
                "is_new_user": not has_custom_password,
                "user": {
                    "email": user.email,
                    "name": user.first_name or name or email.split("@")[0],
                },
            })
        else:
            user = User.objects.create(
                username=email,
                email=email,
                first_name=name,
                is_active=True,
            )
            if password:
                user.set_password(password)
                user.save()
            else:
                user.set_unusable_password()
                user.save()

            login(request, user)
            return JsonResponse({
                "message": "Google registration successful",
                "is_new_user": True,
                "user": {
                    "email": user.email,
                    "name": user.first_name or name or email.split("@")[0],
                },
            })


class ForgotPasswordView(BaseView):
    """POST /api/forgot-password/ — Send a password-reset OTP."""

    def process(self, request, data, files) -> JsonResponse:
        email: str = data.get("email", "").strip()
        if not email:
            return JsonResponse({"error": "Email is required"}, status=400)

        try:
            user = User.objects.get(username=email)
            AuthService.send_password_reset_otp(user, email)
        except User.DoesNotExist:
            pass  # Fail silently to prevent email enumeration

        return JsonResponse(
            {"message": "If that email is registered, an OTP has been sent."}
        )


class ResetPasswordView(BaseView):
    """POST /api/reset-password/ — Set a new password using OTP."""

    def process(self, request, data, files) -> JsonResponse:
        email: str = data.get("email", "").strip()
        otp_code: str = data.get("otp", "").strip()
        new_password: str = data.get("new_password", "")

        if not email or not otp_code or not new_password:
            return JsonResponse(
                {"error": "Email, OTP, and new password are all required"}, status=400
            )
        if len(new_password) < 8:
            return JsonResponse(
                {"error": "Password must be at least 8 characters"}, status=400
            )

        try:
            user = User.objects.get(username=email)
        except User.DoesNotExist:
            return JsonResponse({"error": "User not found"}, status=404)

        otp_record = AuthService.find_otp(user, otp_code)
        if not otp_record:
            return JsonResponse({"error": "Invalid OTP"}, status=400)
        if not otp_record.is_valid():
            otp_record.delete()
            return JsonResponse(
                {"error": "OTP has expired. Please request a new one."}, status=400
            )

        user.set_password(new_password)
        user.save()
        otp_record.delete()
        return JsonResponse(
            {"message": "Password reset successfully. You can now sign in."}
        )


class GenerateEmailUpdateOTPView(BaseView):
    """POST /api/generate-email-update-otp/ — Send an OTP to the new email address."""

    def process(self, request, data, files) -> JsonResponse:
        old_email: str = data.get("old_email", "")
        new_email: str = data.get("new_email", "")

        if not old_email or not new_email:
            return JsonResponse(
                {"error": "Old and new email are required"}, status=400
            )
        if User.objects.filter(username=new_email).exists():
            return JsonResponse(
                {"error": "This email address is already in use."}, status=400
            )

        try:
            user = User.objects.get(username=old_email)
        except User.DoesNotExist:
            return JsonResponse({"error": "Original user not found."}, status=404)

        AuthService.send_email_update_otp(user, new_email)
        return JsonResponse({"message": "OTP sent successfully to the new email."})


class UpdateEmailView(BaseView):
    """POST /api/update-email/ — Change the user's email after OTP verification."""

    def process(self, request, data, files) -> JsonResponse:
        old_email: str = (data.get("old_email") or "").strip()
        new_email: str = (data.get("new_email") or "").strip()
        otp_code: str = data.get("otp", "")

        if not old_email or not new_email:
            return JsonResponse(
                {"error": "Both old email and new email are required"}, status=400
            )
        if not otp_code or len(str(otp_code)) != 6:
            return JsonResponse(
                {"error": "Valid 6-digit OTP is required"}, status=400
            )

        try:
            user = User.objects.get(username=old_email)
        except User.DoesNotExist:
            return JsonResponse(
                {"error": "Original user not found. Please log in again."}, status=404
            )

        otp_record = AuthService.find_otp(user, otp_code)
        if not otp_record:
            return JsonResponse({"error": "Invalid OTP"}, status=400)
        if not otp_record.is_valid():
            otp_record.delete()
            return JsonResponse({"error": "OTP has expired"}, status=400)

        if User.objects.filter(username=new_email).exists():
            return JsonResponse(
                {"error": "This email address is already in use."}, status=400
            )

        # username == email in this system — update both
        user.email = new_email
        user.username = new_email
        user.save()
        otp_record.delete()
        return JsonResponse({"message": "Email updated successfully"})
