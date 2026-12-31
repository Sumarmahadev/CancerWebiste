from datetime import timedelta

from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import User

from .models import Camp


class BookingTests(APITestCase):
    def setUp(self):
        self.first = User.objects.create_user("a@example.com", "x", full_name="A")
        self.second = User.objects.create_user("b@example.com", "x", full_name="B")
        self.camp = self.make(is_sample=True, capacity=1)

    def make(self, days=5, capacity=5, city="Mysuru", **extra):
        return Camp.objects.create(
            organiser=self.first, title="T", venue="V", city=city, district=city,
            date=timezone.localdate() + timedelta(days=days), start_time="09:00", end_time="12:00",
            capacity=capacity, **extra,
        )

    def book(self, user, camp=None):
        self.client.force_authenticate(user)
        return self.client.post(f"/api/camps/{(camp or self.camp).pk}/book/")

    def test_list_hides_unverified_and_past_and_filters(self):
        self.make()  # not verified
        self.make(days=-1, is_verified=True)
        other = self.make(city="Hubballi", is_verified=True)
        self.assertEqual(len(self.client.get("/api/camps/").data), 2)
        self.assertEqual([c["id"] for c in self.client.get("/api/camps/?city=hubb").data], [other.pk])
        self.assertEqual(self.client.get("/api/camps/?date=2027-02-30").status_code, 200)

    def test_full_duplicate_cancel_and_rebook(self):
        booking = self.book(self.first).data
        self.assertEqual(self.book(self.first).status_code, 400)
        self.assertEqual(self.book(self.second).data["detail"], "Sorry, this camp is full.")
        self.assertEqual(self.client.post(f"/api/bookings/{booking['id']}/cancel/").status_code, 404)
        self.client.force_authenticate(self.first)
        self.assertEqual(self.client.post(f"/api/bookings/{booking['id']}/cancel/").status_code, 200)
        self.assertEqual(self.book(self.second).status_code, 201)

    def test_cannot_book_hidden_camp_or_without_login(self):
        self.assertEqual(self.book(self.first, self.make()).status_code, 404)
        self.client.force_authenticate(None)
        self.assertEqual(self.client.post(f"/api/camps/{self.camp.pk}/book/").status_code, 401)