from django.shortcuts import render

# Create your views here.
import random

from rest_framework import generics, serializers
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from .models import ContactMessage
from .quotes import QUOTES


class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "message"]


class ContactView(generics.CreateAPIView):
    serializer_class = ContactSerializer
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "contact"


@api_view(["GET"])
@authentication_classes([])
@permission_classes([AllowAny])
def quote(request):
    return Response({"quote": random.choice(QUOTES)})