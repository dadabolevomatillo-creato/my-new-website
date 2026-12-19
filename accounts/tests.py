from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AccountsAuthTests(TestCase):
    def test_signup_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse("accounts:signup"),
            {
                "username": "testuser",
                "email": "test@example.com",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
        )
        self.assertRedirects(response, reverse("videos:home"))
        self.assertTrue(User.objects.filter(username="testuser").exists())
        self.assertIn("_auth_user_id", self.client.session)

    def test_login_and_logout(self):
        User.objects.create_user(username="alice", password="Password123!")

        login_resp = self.client.post(
            reverse("accounts:login"),
            {"username": "alice", "password": "Password123!"},
        )
        self.assertRedirects(login_resp, reverse("videos:home"))
        self.assertIn("_auth_user_id", self.client.session)

        logout_resp = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(logout_resp, reverse("videos:home"))
        self.assertNotIn("_auth_user_id", self.client.session)
