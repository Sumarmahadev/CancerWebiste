from django.urls import path

from . import views

urlpatterns = [
    path("donor/", views.DonorView.as_view()),
    path("donor/requests/<int:pk>/accept/", views.AcceptView.as_view()),
    path("blood-requests/", views.MyRequestsView.as_view()),
    path("blood-requests/<int:pk>/close/", views.CloseView.as_view()),
]