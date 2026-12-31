from django.urls import path

from . import password, views

urlpatterns = [
    path("register/", views.RegisterView.as_view()),
    path("login/", views.LoginView.as_view()),
    path("refresh/", views.RefreshView.as_view()),
    path("logout/", views.LogoutView.as_view()),
    path("me/", views.MeView.as_view()),
    path("password/forgot/", password.ForgotPasswordView.as_view()),
    path("password/reset/", password.ResetPasswordView.as_view()),
]