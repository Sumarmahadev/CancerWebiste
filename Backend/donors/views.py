from django.shortcuts import render

# Create your views here.
"""Donor matching. Phone numbers are only shared after a donor accepts."""
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import generics, serializers, status
from rest_framework.response import Response as Reply
from rest_framework.views import APIView

from .models import BloodRequest, Donor, Response

MAX_OPEN_REQUESTS = 3
ALL = ["O-", "O+", "A-", "A+", "B-", "B+", "AB-", "AB+"]
# For each patient group, the donor groups whose red cells are compatible.
RED_CELL_DONORS = {
    "O-": ["O-"],
    "O+": ["O-", "O+"],
    "A-": ["O-", "A-"],
    "A+": ["O-", "O+", "A-", "A+"],
    "B-": ["O-", "B-"],
    "B+": ["O-", "O+", "B-", "B+"],
    "AB-": ["O-", "A-", "B-", "AB-"],
    "AB+": ALL,
}


def can_help(donor_group, patient_group, component):
    if component == "platelets":
        # Kept strict (same ABO group). The blood bank makes the final decision.
        return donor_group.rstrip("+-") == patient_group.rstrip("+-")
    return donor_group in RED_CELL_DONORS[patient_group]


def open_requests():
    return BloodRequest.objects.filter(is_open=True, is_verified=True, needed_by__gte=timezone.localdate())


def public_fields(item):
    """What any matching donor may see. No phone number."""
    return {
        "id": item.id, "blood_group": item.blood_group, "component": item.component,
        "units": item.units, "hospital": item.hospital, "city": item.city, "needed_by": item.needed_by,
    }


class DonorSerializer(serializers.ModelSerializer):
    phone = serializers.RegexField(r"^\+?\d{10,14}$", write_only=True, error_messages={"invalid": "Enter a valid phone number."})
    adult = serializers.BooleanField(write_only=True)

    class Meta:
        model = Donor
        fields = ["blood_group", "city", "available", "phone", "adult"]

    def validate_adult(self, value):
        if not value:
            raise serializers.ValidationError("Donors must be 18 or older.")
        return value


class DonorView(APIView):
    def get(self, request):
        donor = Donor.objects.filter(user=request.user).first()
        if not donor:
            return Reply({"donor": None, "requests": []})

        accepted = donor.responses.filter(request__in=open_requests()).select_related("request__requester")
        mine = [
            {**public_fields(r.request), "accepted": True, "contact": r.request.requester.full_name, "phone": r.request.phone}
            for r in accepted
        ]
        matches = []
        if donor.available:
            others = open_requests().filter(city__iexact=donor.city).exclude(requester=request.user)
            others = others.exclude(responses__donor=donor).order_by("needed_by")
            matches = [
                {**public_fields(item), "accepted": False}
                for item in others
                if can_help(donor.blood_group, item.blood_group, item.component)
            ]
        profile = {**DonorSerializer(donor).data, "phone": request.user.phone}
        return Reply({"donor": profile, "requests": mine + matches})

    def put(self, request):
        donor = Donor.objects.filter(user=request.user).first()
        serializer = DonorSerializer(donor, data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        data.pop("adult")
        request.user.phone = data.pop("phone")
        request.user.save(update_fields=["phone"])
        serializer.save(user=request.user)
        return self.get(request)


class AcceptView(APIView):
    def post(self, request, pk):
        donor = get_object_or_404(Donor, user=request.user, available=True)
        item = get_object_or_404(open_requests().exclude(requester=request.user), pk=pk, city__iexact=donor.city)
        if not can_help(donor.blood_group, item.blood_group, item.component):
            return Reply({"detail": "Your blood group does not match this request."}, status=status.HTTP_400_BAD_REQUEST)
        Response.objects.get_or_create(request=item, donor=donor)
        return Reply({"contact": item.requester.full_name, "phone": item.phone})

    def delete(self, request, pk):
        Response.objects.filter(request_id=pk, donor__user=request.user).delete()
        return Reply(status=status.HTTP_204_NO_CONTENT)


class BloodRequestSerializer(serializers.ModelSerializer):
    phone = serializers.RegexField(r"^\+?\d{10,14}$", error_messages={"invalid": "Enter a valid phone number."})
    units = serializers.IntegerField(min_value=1, max_value=20)
    donors = serializers.SerializerMethodField()

    class Meta:
        model = BloodRequest
        fields = [
            "id", "blood_group", "component", "units", "hospital", "city", "needed_by",
            "phone", "is_verified", "is_open", "donors",
        ]
        read_only_fields = ["is_verified", "is_open"]

    def validate_needed_by(self, value):
        if value < timezone.localdate():
            raise serializers.ValidationError("The date cannot be in the past.")
        return value

    def get_donors(self, item):
        if not item.is_open:
            return []
        return [
            {"name": r.donor.user.full_name, "phone": r.donor.user.phone, "blood_group": r.donor.blood_group}
            for r in item.responses.select_related("donor__user")
        ]


class MyRequestsView(generics.ListCreateAPIView):
    serializer_class = BloodRequestSerializer

    def get_queryset(self):
        return self.request.user.blood_requests.order_by("-created_at")

    def perform_create(self, serializer):
        active = self.request.user.blood_requests.filter(is_open=True, needed_by__gte=timezone.localdate())
        if active.count() >= MAX_OPEN_REQUESTS:
            raise serializers.ValidationError({"detail": "Close an existing request before adding another."})
        serializer.save(requester=self.request.user)


class CloseView(APIView):
    def post(self, request, pk):
        item = get_object_or_404(BloodRequest, pk=pk, requester=request.user)
        item.is_open = False
        item.save(update_fields=["is_open"])
        return Reply(BloodRequestSerializer(item).data)