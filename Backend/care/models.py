# Create your models here.
"""Private health notes. Deliberately not registered in the Django admin."""
from django.conf import settings
from django.db import models


class Appointment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="appointments")
    title = models.CharField(max_length=120)
    place = models.CharField(max_length=150, blank=True)
    date = models.DateField()
    time = models.TimeField()

    class Meta:
        ordering = ["date", "time"]


class Medicine(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="medicines")
    name = models.CharField(max_length=120)
    instructions = models.CharField(max_length=200, blank=True)
    time = models.TimeField()
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    last_taken = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["time", "name"]