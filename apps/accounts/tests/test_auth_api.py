from django.urls import reverse
from rest_framework.test import APITestCase

from apps.accounts.models import Organization, User


class AuthApiTests(APITestCase):
    def setUp(self):
        self.org = Organization.objects.create(name="Org A", subscription_plan="Basic")
        self.user = User.objects.create(username="alice", organization=self.org, role="Admin")
        self.user.set_password("password123")
        self.user.save(update_fields=["password"])

    def test_login_refresh_logout_flow(self):
        login_url = reverse("auth-login")
        resp = self.client.post(login_url, {"username": "alice", "password": "password123"}, format="json")
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.data["success"])
        tokens = resp.data["data"]
        self.assertIn("access", tokens)
        self.assertIn("refresh", tokens)

        refresh_url = reverse("auth-refresh")
        resp2 = self.client.post(refresh_url, {"refresh": tokens["refresh"]}, format="json")
        self.assertEqual(resp2.status_code, 200)
        self.assertTrue(resp2.data["success"])
        self.assertIn("access", resp2.data["data"])

        # Logout requires auth
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        logout_url = reverse("auth-logout")
        resp3 = self.client.post(logout_url, {"refresh": tokens["refresh"]}, format="json")
        self.assertEqual(resp3.status_code, 200)
        self.assertTrue(resp3.data["success"])
