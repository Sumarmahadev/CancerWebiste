from django.db import models


from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q


class Camp(models.Model):
    organiser = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="camps")
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    venue = models.CharField(max_length=200)
    city = models.CharField(max_length=80)
    district = models.CharField(max_length=80)
    state = models.CharField(max_length=80, default="Karnataka")
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    capacity = models.PositiveIntegerField()
    fee = models.PositiveIntegerField(default=0, help_text="In rupees. 0 means free.")
    source_url = models.URLField(blank=True, help_text="Official announcement for this camp.")
    is_verified = models.BooleanField(default=False, help_text="Set by an administrator after checking.")
    is_sample = models.BooleanField(default=False, help_text="Demo data, not a real camp.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date", "start_time"]
        indexes = [models.Index(fields=["district", "date"])]
        constraints = [
            models.CheckConstraint(condition=Q(end_time__gt=F("start_time")), name="camp_ends_after_start"),
            models.CheckConstraint(condition=Q(capacity__gt=0), name="camp_capacity_positive"),
        ]

    def clean(self):
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValidationError({"end_time": "End time must be after start time."})

    def __str__(self):
        return f"{self.title} ({self.city}, {self.date})"


class Booking(models.Model):
    class Status(models.TextChoices):
        BOOKED = "booked", "Booked"
        CANCELLED = "cancelled", "Cancelled"
        ATTENDED = "attended", "Attended"

    camp = models.ForeignKey(Camp, on_delete=models.CASCADE, related_name="bookings")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.BOOKED)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            # One live booking per person per camp; a cancelled one does not block rebooking.
            models.UniqueConstraint(
                fields=["camp", "user"], condition=~Q(status="cancelled"), name="one_active_booking_per_camp"
            )
        ]

    def __str__(self):
        return f"{self.user} -> {self.camp}"