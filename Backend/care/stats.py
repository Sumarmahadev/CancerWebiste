"""Totals for administrators. Counts only; no personal or health details."""
from django.db.models import Count, Q
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response

from accounts.models import User
from camps.models import Booking, Camp
from donors.models import BloodRequest, Donor


@api_view(["GET"])
def stats(request):
    if request.user.role != "admin":
        return Response({"detail": "Administrators only."}, status=403)
    real = Camp.objects.filter(is_sample=False)
    districts = (
        real.values("district")
        .annotate(camps=Count("id"), upcoming=Count("id", filter=Q(date__gte=timezone.localdate(), is_verified=True)))
        .order_by("district")
    )
    return Response({
        "totals": {
            "Users": User.objects.count(),
            "Camps waiting for verification": real.filter(is_verified=False).count(),
            "Active bookings": Booking.objects.filter(status="booked", camp__is_sample=False).count(),
            "Available donors": Donor.objects.filter(available=True).count(),
            "Open blood requests": BloodRequest.objects.filter(is_open=True, needed_by__gte=timezone.localdate()).count(),
        },
        "districts": list(districts),
    })