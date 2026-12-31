from django.conf import settings
from django.db import models

GROUPS = [(g, g) for g in ("O-", "O+", "A-", "A+", "B-", "B+", "AB-", "AB+")]


class Donor(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="donor")
    blood_group = models.CharField(max_length=3, choices=GROUPS)
    city = models.CharField(max_length=80)
    available = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user} ({self.blood_group}, {self.city})"


class BloodRequest(models.Model):
    COMPONENTS = [("blood", "Blood"), ("platelets", "Platelets")]

    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="blood_requests")
    blood_group = models.CharField(max_length=3, choices=GROUPS)
    component = models.CharField(max_length=10, choices=COMPONENTS)
    units = models.PositiveSmallIntegerField()
    hospital = models.CharField(max_length=150)
    city = models.CharField(max_length=80)
    needed_by = models.DateField()
    phone = models.CharField(max_length=15)
    is_verified = models.BooleanField(default=False, help_text="Confirm with the hospital before ticking.")
    is_open = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.blood_group} {self.component}, {self.hospital} ({self.needed_by})"


class Response(models.Model):
    """A donor's offer to help. Creating one shares contact details both ways."""

    request = models.ForeignKey(BloodRequest, on_delete=models.CASCADE, related_name="responses")
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE, related_name="responses")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["request", "donor"], name="one_response_per_donor")]