import re

from django.core import mail
from django.core.cache import cache
from django.db import IntegrityError, transaction
from rest_framework.test import APITestCase

from camps.models import Booking, Camp

from .models import User

DATA = {"email": "Asha@Example.com", "full_name": "Asha Rao", "password": "river-lamp-42-stone"}


class AuthTests(APITestCase):
    def setUp(self):
        cache.clear()  # reset rate limits between tests

    def register(self, **extra):
        return self.client.post("/api/auth/register/", {**DATA, **extra}, format="json")

    def test_register_sets_httponly_cookie_and_hides_refresh_token(self):
        response = self.register()
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["user"]["email"], "asha@example.com")
        self.assertNotIn("refresh", response.data)
        self.assertTrue(response.cookies["refresh_token"]["httponly"])
        self.assertNotEqual(User.objects.get().password, DATA["password"])

    def test_cannot_register_as_admin(self):
        self.assertEqual(self.register(role="admin").status_code, 400)

    def test_duplicate_email_ignores_case(self):
        self.register()
        self.assertEqual(self.register(email="asha@example.com").status_code, 400)

    def test_weak_password_rejected(self):
        self.assertIn("password", self.register(password="12345678").data)

    def test_login_and_me(self):
        self.register()
        bad = self.client.post("/api/auth/login/", {"email": DATA["email"], "password": "wrong"}, format="json")
        self.assertEqual(bad.status_code, 401)
        good = self.client.post("/api/auth/login/", DATA, format="json")
        self.assertEqual(good.status_code, 200)
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {good.data['access']}")
        self.assertEqual(self.client.get("/api/auth/me/").data["full_name"], "Asha Rao")
        changed = self.client.patch("/api/auth/me/", {"city": "Mysuru", "role": "admin"}, format="json")
        self.assertEqual((changed.data["city"], changed.data["role"]), ("Mysuru", "patient"))

    def test_refresh_rotates_and_logout_revokes(self):
        first = self.register().cookies["refresh_token"].value
        second = self.client.post("/api/auth/refresh/")
        self.assertEqual(second.status_code, 200)
        latest = second.cookies["refresh_token"].value
        self.assertNotEqual(first, latest)
        self.client.cookies["refresh_token"] = first
        self.assertEqual(self.client.post("/api/auth/refresh/").status_code, 401)
        self.client.cookies["refresh_token"] = latest
        self.assertEqual(self.client.post("/api/auth/logout/").status_code, 204)
        self.client.cookies["refresh_token"] = latest
        self.assertEqual(self.client.post("/api/auth/refresh/").status_code, 401)

    def test_login_is_rate_limited(self):
        codes = [self.client.post("/api/auth/login/", DATA, format="json").status_code for _ in range(11)]
        self.assertEqual(codes[-1], 429)


class PasswordResetTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.old_session = self.client.post("/api/auth/register/", DATA, format="json").cookies["refresh_token"].value

    def forgot(self, email):
        return self.client.post("/api/auth/password/forgot/", {"email": email}, format="json")

    def test_unknown_email_looks_the_same_and_sends_nothing(self):
        unknown = self.forgot("nobody@example.com")
        self.assertEqual(len(mail.outbox), 0)
        self.assertEqual(unknown.data, self.forgot(DATA["email"]).data)
        self.assertEqual(len(mail.outbox), 1)

    def test_link_works_once_and_ends_old_sessions(self):
        self.forgot(DATA["email"])
        uid, token = re.search(r"uid=([^&]+)&token=(\S+)", mail.outbox[0].body).groups()
        url, body = "/api/auth/password/reset/", {"uid": uid, "token": token, "password": "new-garden-77-moon"}
        self.assertEqual(self.client.post(url, {**body, "password": "123"}, format="json").status_code, 400)
        self.assertEqual(self.client.post(url, body, format="json").status_code, 200)
        self.assertEqual(self.client.post(url, body, format="json").status_code, 400)
        self.assertTrue(User.objects.get().check_password("new-garden-77-moon"))
        self.client.cookies["refresh_token"] = self.old_session
        self.assertEqual(self.client.post("/api/auth/refresh/").status_code, 401)


class ModelAndPublicApiTests(APITestCase):
    def setUp(self):
        cache.clear()

    def test_one_active_booking_per_camp(self):
        user = User.objects.create_user("a@example.com", "x", full_name="A")
        camp = Camp.objects.create(
            organiser=user, title="Sample", venue="Hall", city="Mysuru", district="Mysuru",
            date="2027-01-10", start_time="09:00", end_time="13:00", capacity=5, is_sample=True,
        )
        booking = Booking.objects.create(camp=camp, user=user)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Booking.objects.create(camp=camp, user=user)
        booking.status = Booking.Status.CANCELLED
        booking.save()
        Booking.objects.create(camp=camp, user=user)

    def test_contact_and_quote(self):
        ok = self.client.post("/api/contact/", {"name": "R", "email": "r@example.com", "message": "Hi"}, format="json")
        self.assertEqual(ok.status_code, 201)
        self.assertEqual(self.client.post("/api/contact/", {}, format="json").status_code, 400)
        self.assertIn("quote", self.client.get("/api/quote/").data)