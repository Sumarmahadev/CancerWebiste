# Create your tests here.
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import User


class CareTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user("a@example.com", "x", full_name="A")
        self.other = User.objects.create_user("b@example.com", "x", full_name="B")
        self.client.force_authenticate(self.owner)

    def test_private_to_owner(self):
        data = {"name": "M", "time": "08:00", "start_date": str(timezone.localdate())}
        pk = self.client.post("/api/care/medicines/", data, format="json").data["id"]
        self.assertTrue(self.client.post(f"/api/care/medicines/{pk}/taken/").data["taken_today"])
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get("/api/care/medicines/").data, [])
        self.assertEqual(self.client.delete(f"/api/care/medicines/{pk}/").status_code, 404)
        self.assertEqual(self.client.post(f"/api/care/medicines/{pk}/taken/").status_code, 404)
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get("/api/care/medicines/").status_code, 401)

    def test_bad_dates(self):
        past = {"title": "T", "date": "2020-01-01", "time": "09:00"}
        self.assertEqual(self.client.post("/api/care/appointments/", past, format="json").status_code, 400)
        data = {"name": "M", "time": "08:00", "start_date": "2027-02-01", "end_date": "2027-01-01"}
        self.assertEqual(self.client.post("/api/care/medicines/", data, format="json").status_code, 400)

    def test_stats_admin_only(self):
        self.assertEqual(self.client.get("/api/stats/").status_code, 403)
        self.owner.role = "admin"
        self.assertEqual(self.client.get("/api/stats/").status_code, 200)