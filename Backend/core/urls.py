from django.urls import path

from care import stats

from . import helper, schemes, views

urlpatterns = [
    path("contact/", views.ContactView.as_view()),
    path("quote/", views.quote),
    path("schemes/check/", schemes.check_schemes),
    path("helper/ask/", helper.ask),
    path("stats/", stats.stats),
]