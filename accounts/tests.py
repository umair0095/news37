from datetime import date, timedelta
from io import StringIO
from typing import Any

from django.core.management import call_command
from django.http import HttpResponse
from django.test import Client, TestCase
from django.urls import reverse

from .management.commands.seed_users import TEST_PASSWORD, TEST_USERS
from .models import User

PASSWORD = "Str0ng-Test-Pass!"


class AuthApiTestCase(TestCase):
    def setUp(self) -> None:
        self.user = User.objects.create_user(
            username="alice",
            email="alice@example.com",
            password=PASSWORD,
            date_of_birth=date(2000, 1, 15),
        )

    def post_json(self, name: str, data: dict[str, Any]) -> HttpResponse:
        return self.client.post(reverse(name), data, content_type="application/json")

    def patch_json(self, name: str, data: dict[str, Any]) -> HttpResponse:
        return self.client.patch(reverse(name), data, content_type="application/json")

    def signup_data(self, **overrides: Any) -> dict[str, Any]:
        data = {
            "username": "bob",
            "email": "bob@example.com",
            "date_of_birth": "2001-05-20",
            "password1": PASSWORD,
            "password2": PASSWORD,
        }
        data.update(overrides)
        return data


class SignupTests(AuthApiTestCase):
    def test_signup_creates_user_and_logs_in(self) -> None:
        response = self.post_json("accounts:signup", self.signup_data())
        self.assertEqual(response.status_code, 201)
        self.assertTrue(User.objects.filter(username="bob").exists())
        me = self.client.get(reverse("accounts:me")).json()
        self.assertEqual(me["user"]["username"], "bob")
        self.assertEqual(me["user"]["date_of_birth"], "2001-05-20")

    def test_signup_rejects_mismatched_passwords(self) -> None:
        response = self.post_json("accounts:signup", self.signup_data(password2="Different-Pass-1!"))
        self.assertEqual(response.status_code, 400)
        self.assertIn("password2", response.json()["errors"])

    def test_signup_rejects_duplicate_email(self) -> None:
        response = self.post_json("accounts:signup", self.signup_data(email="alice@example.com"))
        self.assertEqual(response.status_code, 400)
        self.assertIn("email", response.json()["errors"])

    def test_signup_rejects_future_date_of_birth(self) -> None:
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        response = self.post_json("accounts:signup", self.signup_data(date_of_birth=tomorrow))
        self.assertEqual(response.status_code, 400)
        self.assertIn("date_of_birth", response.json()["errors"])

    def test_signup_rejects_invalid_json(self) -> None:
        response = self.client.post(
            reverse("accounts:signup"), "not json", content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)

    def test_signup_rejects_users_under_13(self) -> None:
        today = date.today()
        too_young = date(today.year - 12, 12, 31).isoformat()
        response = self.post_json("accounts:signup", self.signup_data(date_of_birth=too_young))
        self.assertEqual(response.status_code, 400)
        self.assertIn("date_of_birth", response.json()["errors"])

    def test_signup_accepts_users_aged_13(self) -> None:
        today = date.today()
        old_enough = date(today.year - 13, 1, 1).isoformat()
        response = self.post_json("accounts:signup", self.signup_data(date_of_birth=old_enough))
        self.assertEqual(response.status_code, 201)


class LoginLogoutTests(AuthApiTestCase):
    def test_login_with_correct_password(self) -> None:
        response = self.post_json("accounts:login", {"username": "alice", "password": PASSWORD})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["user"]["username"], "alice")

    def test_login_with_wrong_password(self) -> None:
        response = self.post_json("accounts:login", {"username": "alice", "password": "wrong"})
        self.assertEqual(response.status_code, 401)

    def test_login_rejects_get(self) -> None:
        response = self.client.get(reverse("accounts:login"))
        self.assertEqual(response.status_code, 405)

    def test_logout_ends_session(self) -> None:
        self.client.force_login(self.user)
        response = self.post_json("accounts:logout", {})
        self.assertEqual(response.status_code, 200)
        me = self.client.get(reverse("accounts:me")).json()
        self.assertIsNone(me["user"])

    def test_me_when_logged_out(self) -> None:
        response = self.client.get(reverse("accounts:me"))
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.json()["user"])


class ProfileTests(AuthApiTestCase):
    def test_profile_requires_login(self) -> None:
        response = self.client.get(reverse("accounts:profile"))
        self.assertEqual(response.status_code, 401)

    def test_get_profile(self) -> None:
        self.client.force_login(self.user)
        response = self.client.get(reverse("accounts:profile"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["user"]["email"], "alice@example.com")

    def test_patch_profile_updates_fields(self) -> None:
        self.client.force_login(self.user)
        response = self.patch_json(
            "accounts:profile", {"email": "alice.new@example.com", "date_of_birth": "1999-12-31"}
        )
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "alice.new@example.com")
        self.assertEqual(self.user.date_of_birth, date(1999, 12, 31))
        self.assertEqual(self.user.username, "alice")

    def test_patch_profile_rejects_taken_email(self) -> None:
        User.objects.create_user(username="carol", email="carol@example.com", password=PASSWORD)
        self.client.force_login(self.user)
        response = self.patch_json("accounts:profile", {"email": "carol@example.com"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("email", response.json()["errors"])


class CsrfTests(AuthApiTestCase):
    def test_csrf_endpoint_sets_cookie(self) -> None:
        response = self.client.get(reverse("accounts:csrf"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("csrftoken", response.cookies)

    def test_post_without_csrf_token_is_rejected(self) -> None:
        client = Client(enforce_csrf_checks=True)
        response = client.post(
            reverse("accounts:login"),
            {"username": "alice", "password": PASSWORD},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 403)


class SeedUsersCommandTests(TestCase):
    def seed(self) -> None:
        call_command("seed_users", stdout=StringIO())

    def test_creates_five_users_who_can_log_in(self) -> None:
        self.seed()
        self.assertEqual(User.objects.count(), len(TEST_USERS))
        for username, _, _ in TEST_USERS:
            self.assertTrue(self.client.login(username=username, password=TEST_PASSWORD))

    def test_running_twice_does_not_duplicate_users(self) -> None:
        self.seed()
        self.seed()
        self.assertEqual(User.objects.count(), len(TEST_USERS))
