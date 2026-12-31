from django.db import transaction
from django.db.models import Count, F, Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_date
from rest_framework import generics, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Booking, Camp
from .serializers import BookingSerializer, CampSerializer


def public_camps():
    """Upcoming camps that are safe to show: checked by an admin, or clearly marked demo data."""
    return Camp.objects.filter(Q(is_verified=True) | Q(is_sample=True), date__gte=timezone.localdate())


class CampListView(generics.ListAPIView):
    serializer_class = CampSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        camps = public_camps().annotate(taken=Count("bookings", filter=~Q(bookings__status="cancelled")))
        place = self.request.query_params.get("city", "").strip()
        if place:
            camps = camps.filter(Q(city__icontains=place) | Q(district__icontains=place))
        try:
            day = parse_date(self.request.query_params.get("date", ""))
        except ValueError:  # e.g. 2027-02-30
            day = None
        if day:
            camps = camps.filter(date=day)
        return camps.order_by("date", "start_time")[:100]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        user = self.request.user
        if user.is_authenticated:
            mine = user.bookings.exclude(status="cancelled").values_list("camp_id", flat=True)
            context["my_camp_ids"] = set(mine)
        return context


def error(message):
    return Response({"detail": message}, status=status.HTTP_400_BAD_REQUEST)


class BookView(APIView):
    def post(self, request, pk):
        with transaction.atomic():
            # Writing to the camp row first locks it until we finish, so two people
            # cannot both take the last slot. Works on SQLite and PostgreSQL.
            public_camps().filter(pk=pk).update(capacity=F("capacity"))
            camp = get_object_or_404(public_camps(), pk=pk)
            active = camp.bookings.exclude(status="cancelled")
            if active.filter(user=request.user).exists():
                return error("You have already booked this camp.")
            if active.count() >= camp.capacity:
                return error("Sorry, this camp is full.")
            booking = Booking.objects.create(camp=camp, user=request.user)
        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)


class MyBookingsView(generics.ListAPIView):
    serializer_class = BookingSerializer

    def get_queryset(self):
        return self.request.user.bookings.select_related("camp").order_by("camp__date", "id")


class CancelView(APIView):
    def post(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk, user=request.user)
        if booking.status != Booking.Status.BOOKED or booking.camp.date < timezone.localdate():
            return error("This booking can no longer be cancelled.")
        booking.status = Booking.Status.CANCELLED
        booking.save(update_fields=["status"])
        return Response(BookingSerializer(booking).data)