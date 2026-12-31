from django.urls import path

from . import organiser, views

urlpatterns = [
    path("camps/", views.CampListView.as_view()),
    path("camps/<int:pk>/book/", views.BookView.as_view()),
    path("bookings/", views.MyBookingsView.as_view()),
    path("bookings/<int:pk>/cancel/", views.CancelView.as_view()),
    path("organiser/camps/", organiser.MyCampsView.as_view()),
    path("organiser/camps/<int:pk>/bookings/", organiser.CampBookingsView.as_view()),
    path("organiser/bookings/<int:pk>/attended/", organiser.AttendedView.as_view()),
]