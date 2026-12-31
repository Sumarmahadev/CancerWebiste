"""Auth API.

The short-lived access token is returned in the response body and kept in memory
by React. The long-lived refresh token only ever travels in an HttpOnly cookie,
so page scripts cannot read it. SameSite=Lax stops other sites sending it.
"""
from django.conf import settings
from rest_framework import generics, status
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer, TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User
from .serializers import RegisterSerializer, UserSerializer

COOKIE = "refresh_token"
COOKIE_PATH = "/api/auth/"


def token_response(refresh, user, code=status.HTTP_200_OK):
    response = Response({"access": str(refresh.access_token), "user": UserSerializer(user).data}, status=code)
    set_refresh_cookie(response, str(refresh))
    return response


def set_refresh_cookie(response, value):
    response.set_cookie(
        COOKIE,
        value,
        max_age=int(settings.SIMPLE_JWT["REFRESH_TOKEN_LIFETIME"].total_seconds()),
        httponly=True,
        secure=not settings.DEBUG,
        samesite="Lax",
        path=COOKIE_PATH,
    )


class PublicAuthView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get_authenticate_header(self, request):
        return "Bearer"  # makes bad credentials a 401, not a 403


class RegisterView(PublicAuthView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return token_response(RefreshToken.for_user(user), user, status.HTTP_201_CREATED)


class LoginView(PublicAuthView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        email = str(request.data.get("email", "")).strip().lower()
        password = request.data.get("password", "")
        serializer = TokenObtainPairSerializer(data={"email": email, "password": password})
        serializer.is_valid(raise_exception=True)
        return token_response(RefreshToken(serializer.validated_data["refresh"]), serializer.user)


class RefreshView(PublicAuthView):
    def post(self, request):
        raw = request.COOKIES.get(COOKIE)
        if not raw:
            return Response({"detail": "Not signed in."}, status=status.HTTP_401_UNAUTHORIZED)
        serializer = TokenRefreshSerializer(data={"refresh": raw})
        try:
            serializer.is_valid(raise_exception=True)
            new_refresh = serializer.validated_data["refresh"]
            user = User.objects.get(pk=RefreshToken(new_refresh)["user_id"], is_active=True)
        except (TokenError, AuthenticationFailed, User.DoesNotExist):
            response = Response({"detail": "Session expired."}, status=status.HTTP_401_UNAUTHORIZED)
            response.delete_cookie(COOKIE, path=COOKIE_PATH)
            return response
        response = Response({"access": serializer.validated_data["access"], "user": UserSerializer(user).data})
        set_refresh_cookie(response, new_refresh)
        return response


class LogoutView(PublicAuthView):
    def post(self, request):
        raw = request.COOKIES.get(COOKIE)
        if raw:
            try:
                RefreshToken(raw).blacklist()
            except TokenError:
                pass
        response = Response(status=status.HTTP_204_NO_CONTENT)
        response.delete_cookie(COOKIE, path=COOKIE_PATH)
        return response


class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user