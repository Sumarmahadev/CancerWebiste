"""Forgot and reset password."""
from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken

from .models import User


class PasswordView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"


class ForgotPasswordView(PasswordView):
    def post(self, request):
        email = str(request.data.get("email", "")).strip().lower()
        user = User.objects.filter(email__iexact=email, is_active=True).first()
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            link = f"{settings.FRONTEND_ORIGINS[0]}/reset-password?uid={uid}&token={token}"
            if settings.DEBUG:  # the console email wraps long links, so print a clean copy
                print(f"\nReset link: {link}\n", flush=True)
            send_mail(
                "Reset your password",
                f"Open this link to choose a new password:\n\n{link}\n\nIf you did not ask for this, ignore this email.",
                None,
                [user.email],
            )
        # Same reply either way, so nobody can find out who has an account.
        return Response({"detail": "If that email has an account, a reset link has been sent."})


class ResetPasswordView(PasswordView):
    def post(self, request):
        try:
            pk = urlsafe_base64_decode(str(request.data.get("uid", ""))).decode()
            user = User.objects.get(pk=pk, is_active=True)
        except (ValueError, User.DoesNotExist):
            user = None
        if not user or not default_token_generator.check_token(user, str(request.data.get("token", ""))):
            return Response({"detail": "This reset link is invalid or has expired."}, status=status.HTTP_400_BAD_REQUEST)

        password = str(request.data.get("password", ""))
        try:
            validate_password(password, user)
        except ValidationError as error:
            return Response({"password": error.messages}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(password)
        user.save(update_fields=["password"])
        # Sign out every device that was using the old password.
        for token in OutstandingToken.objects.filter(user=user):
            BlacklistedToken.objects.get_or_create(token=token)
        return Response({"detail": "Password changed. You can now log in."})