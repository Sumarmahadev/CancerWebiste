# Create your views here.
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Appointment, Medicine


class AppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = ["id", "title", "place", "date", "time"]

    def validate_date(self, value):
        if value < timezone.localdate():
            raise serializers.ValidationError("The date cannot be in the past.")
        return value


class MedicineSerializer(serializers.ModelSerializer):
    taken_today = serializers.SerializerMethodField()

    class Meta:
        model = Medicine
        fields = ["id", "name", "instructions", "time", "start_date", "end_date", "taken_today"]

    def get_taken_today(self, medicine):
        return medicine.last_taken == timezone.localdate()

    def validate(self, attrs):
        if attrs.get("end_date") and attrs["end_date"] < attrs["start_date"]:
            raise serializers.ValidationError({"end_date": "End date cannot be before the start date."})
        return attrs


class OwnMixin:
    """Every query is limited to the signed-in user's own rows."""

    def get_queryset(self):
        return self.serializer_class.Meta.model.objects.filter(user=self.request.user)


class OwnListView(OwnMixin, generics.ListCreateAPIView):
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class AppointmentListView(OwnListView):
    serializer_class = AppointmentSerializer

    def get_queryset(self):
        return super().get_queryset().filter(date__gte=timezone.localdate())


class MedicineListView(OwnListView):
    serializer_class = MedicineSerializer


class AppointmentDeleteView(OwnMixin, generics.DestroyAPIView):
    serializer_class = AppointmentSerializer


class MedicineDeleteView(OwnMixin, generics.DestroyAPIView):
    serializer_class = MedicineSerializer


class TakenView(APIView):
    def post(self, request, pk):
        medicine = get_object_or_404(Medicine, pk=pk, user=request.user)
        medicine.last_taken = timezone.localdate()
        medicine.save(update_fields=["last_taken"])
        return Response(MedicineSerializer(medicine).data)