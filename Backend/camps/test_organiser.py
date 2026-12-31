from datetime import timedelta

from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import User

from .models import Booking, Camp


class OrganiserTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user("o@example.com", "x", full_name="O", role="organiser")
        self.other = User.objects.create_user("p@example.com", "x", full_name="P", role="organiser")
        self.patient = User.objects.create_user("q@example.com", "x", full_name="Q")
        self.data = {
            "title": "T", "venue": "V", "city": "Mysuru", "district": "Mysuru",
            "date": str(timezone.localdate()), "start_time": "09:00", "end_time": "12:00",
            "capacity": 5, "is_verified": True,
        }

    def create(self, user, **changes):
        self.client.force_authenticate(user)
        return self.client.post("/api/organiser/camps/", {**self.data, **changes}, format="json")

    def test_patient_is_refused(self):
        self.assertEqual(self.create(self.patient).status_code, 403)

    def test_new_camp_is_unverified_and_checked(self):
        self.assertIs(self.create(self.owner).data["is_verified"], False)
        yesterday = str(timezone.localdate() - timedelta(days=1))
        for bad in ({"date": yesterday}, {"end_time": "08:00"}, {"capacity": 0}):
            self.assertEqual(self.create(self.owner, **bad).status_code, 400, bad)

    def test_only_owner_sees_bookings_and_marks_attendance(self):
        camp = Camp.objects.get(pk=self.create(self.owner).data["id"])
        booking = Booking.objects.create(camp=camp, user=self.patient)
        listing, mark = f"/api/organiser/camps/{camp.pk}/bookings/", f"/api/organiser/bookings/{booking.pk}/attended/"
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(listing).status_code, 404)
        self.assertEqual(self.client.post(mark).status_code, 404)
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.get(listing).data[0]["name"], "Q")
        self.assertEqual(self.client.get("/api/organiser/camps/").data[0]["booked"], 1)
        self.assertEqual(self.client.post(mark).data["status"], "attended")