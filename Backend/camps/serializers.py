from rest_framework import serializers

from .models import Booking, Camp


class CampSerializer(serializers.ModelSerializer):
    slots_left = serializers.SerializerMethodField()
    booked_by_me = serializers.SerializerMethodField()

    class Meta:
        model = Camp
        fields = [
            "id", "title", "description", "venue", "city", "district", "date", "start_time",
            "end_time", "fee", "source_url", "is_sample", "slots_left", "booked_by_me",
        ]

    def get_slots_left(self, camp):
        return max(camp.capacity - camp.taken, 0)

    def get_booked_by_me(self, camp):
        return camp.pk in self.context.get("my_camp_ids", ())


class BookingSerializer(serializers.ModelSerializer):
    camp_title = serializers.CharField(source="camp.title")
    venue = serializers.CharField(source="camp.venue")
    city = serializers.CharField(source="camp.city")
    date = serializers.DateField(source="camp.date")
    start_time = serializers.TimeField(source="camp.start_time")

    class Meta:
        model = Booking
        fields = ["id", "status", "camp_title", "venue", "city", "date", "start_time"]