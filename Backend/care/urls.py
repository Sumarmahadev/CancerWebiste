from django.urls import path

from . import views

urlpatterns = [
    path("care/appointments/", views.AppointmentListView.as_view()),
    path("care/appointments/<int:pk>/", views.AppointmentDeleteView.as_view()),
    path("care/medicines/", views.MedicineListView.as_view()),
    path("care/medicines/<int:pk>/", views.MedicineDeleteView.as_view()),
    path("care/medicines/<int:pk>/taken/", views.TakenView.as_view()),
]