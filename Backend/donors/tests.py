from django.test import TestCase

# Create your tests here.
from django.utils import timezone
from rest_framework.test import APITestCase

from accounts.models import User

from .models import BloodRequest
from .views import can_help


class DonorTests(APITestCase):
    def setUp(self):
        self.family = User.objects.create_user("f@example.com", "x", full_name="Family")
        self.giver = User.objects.create_user("d@example.com", "x", full_name="Donor")

    def as_user(self, user):
        self.client.force_authenticate(user)

    def make_request(self):
        self.as_user(self.family)
        data = {
            "blood_group": "A+", "component": "blood", "units": 2, "hospital": "H", "city": "Mysuru",
            "needed_by": str(timezone.localdate()), "phone": "9000000001",
        }
        return self.client.post("/api/blood-requests/", data, format="json")

    def register_donor(self, group="O+", adult=True):
        self.as_user(self.giver)
        data = {"blood_group": group, "city": "mysuru", "available": True, "phone": "9000000002", "adult": adult}
        return self.client.put("/api/donor/", data, format="json")

    def test_compatibility(self):
        self.assertTrue(can_help("O-", "AB+", "blood"))
        self.assertFalse(can_help("A+", "O+", "blood"))
        self.assertTrue(can_help("A-", "A+", "platelets"))
        self.assertFalse(can_help("O-", "A+", "platelets"))

    def test_minors_refused(self):
        self.assertEqual(self.register_donor(adult=False).status_code, 400)

    def test_phone_hidden_until_accept_and_after_close(self):
        pk = self.make_request().data["id"]
        self.assertEqual(self.register_donor().data["requests"], [])  # not verified yet
        BloodRequest.objects.update(is_verified=True)
        listed = self.client.get("/api/donor/").data["requests"]
        self.assertNotIn("phone", listed[0])
        self.assertEqual(self.client.post(f"/api/donor/requests/{pk}/accept/").data["phone"], "9000000001")
        self.as_user(self.family)
        self.assertEqual(self.client.get("/api/blood-requests/").data[0]["donors"][0]["phone"], "9000000002")
        self.client.post(f"/api/blood-requests/{pk}/close/")
        self.assertEqual(self.client.get("/api/blood-requests/").data[0]["donors"], [])
        self.as_user(self.giver)
        self.assertEqual(self.client.get("/api/donor/").data["requests"], [])

    def test_wrong_group_cannot_accept(self):
        pk = self.make_request().data["id"]
        BloodRequest.objects.update(is_verified=True)
        self.register_donor(group="B+")
        self.assertEqual(self.client.post(f"/api/donor/requests/{pk}/accept/").status_code, 400)

    def test_limit_on_open_requests(self):
        codes = [self.make_request().status_code for _ in range(4)]
        self.assertEqual(codes, [201, 201, 201, 400])