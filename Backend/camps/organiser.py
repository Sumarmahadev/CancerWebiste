"""Organiser dashboard: add camps, see registrations, mark attendance."""
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, serializers, status
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Booking, Camp


class IsOrganiser(BasePermission):
    message = "Only camp organisers can do this."

    def has_permission(self, request, view):
        return request.user.role in ("organiser", "admin")


class OrganiserCampSerializer(serializers.ModelSerializer):
    booked = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Camp
        fields = [
            "id", "title", "description", "venue", "city", "district", "date", "start_time",
            "end_time", "capacity", "fee", "source_url", "is_verified", "booked",
        ]
        read_only_fields = ["is_verified"]  # only an administrator can approve a camp

    def validate_date(self, value):
        if value < timezone.localdate():
            raise serializers.ValidationError("The date cannot be in the past.")
        return value

    def validate_capacity(self, value):
        if value < 1:
            raise serializers.ValidationError("Capacity must be at least 1.")
        return value

    def validate(self, attrs):
        if attrs["end_time"] <= attrs["start_time"]:
            raise serializers.ValidationError({"end_time": "End time must be after start time."})
        return attrs


class MyCampsView(generics.ListCreateAPIView):
    serializer_class = OrganiserCampSerializer
    permission_classes = [IsAuthenticated, IsOrganiser]

    def get_queryset(self):
        return (
            self.request.user.camps.annotate(booked=Count("bookings", filter=~Q(bookings__status="cancelled")))
            .order_by("-date", "start_time")
        )

    def perform_create(self, serializer):
        serializer.save(organiser=self.request.user)


def attendee(booking):
    user = booking.user
    return {"id": booking.id, "name": user.full_name, "email": user.email, "phone": user.phone, "status": booking.status}


class CampBookingsView(APIView):
    permission_classes = [IsAuthenticated, IsOrganiser]

    def get(self, request, pk):
        camp = get_object_or_404(Camp, pk=pk, organiser=request.user)
        bookings = camp.bookings.exclude(status="cancelled").select_related("user").order_by("created_at")
        return Response([attendee(booking) for booking in bookings])


class AttendedView(APIView):
    permission_classes = [IsAuthenticated, IsOrganiser]

    def post(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk, camp__organiser=request.user)
        if booking.status != Booking.Status.BOOKED or booking.camp.date > timezone.localdate():
            return Response(
                {"detail": "Attendance can be marked only for active bookings, on or after the camp date."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        booking.status = Booking.Status.ATTENDED
        booking.save(update_fields=["status"])
        return Response(attendee(booking))