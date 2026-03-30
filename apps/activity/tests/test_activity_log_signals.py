from rest_framework.test import APITestCase

from apps.accounts.models import Organization, User
from apps.activity.models import ActivityLog


def login_and_get_access(client, username: str, password: str) -> str:
    resp = client.post(
        "/api/v1/auth/login/",
        {"username": username, "password": password},
        format="json",
    )
    assert resp.status_code == 200, resp.data
    return resp.data["data"]["access"]


class ActivityLogSignalTests(APITestCase):
    def setUp(self):
        self.org = Organization.objects.create(name="Org A", subscription_plan="Basic")
        self.manager = User.objects.create(username="manager", organization=self.org, role="Manager")
        self.manager.set_password("pass")
        self.manager.save(update_fields=["password"])

    def test_company_and_contact_actions_logged(self):
        access = login_and_get_access(self.client, "manager", "pass")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

        # Create company
        resp_company = self.client.post(
            "/api/v1/companies/",
            {"name": "Acme"},
            format="json",
        )
        self.assertEqual(resp_company.status_code, 201)
        company_id = resp_company.data["data"]["id"]

        # Create contact (nested)
        resp_contact = self.client.post(
            f"/api/v1/companies/{company_id}/contacts/",
            {"full_name": "Bob", "email": "bob@example.com"},
            format="json",
        )
        self.assertEqual(resp_contact.status_code, 201)
        contact_id = resp_contact.data["data"]["id"]

        # Update contact
        resp_update = self.client.patch(
            f"/api/v1/contacts/{contact_id}/",
            {"role": "CTO"},
            format="json",
        )
        self.assertEqual(resp_update.status_code, 200)

        # Delete contact (requires admin; temporarily elevate role)
        self.manager.role = "Admin"
        self.manager.save(update_fields=["role"])
        resp_delete = self.client.delete(f"/api/v1/contacts/{contact_id}/")
        self.assertEqual(resp_delete.status_code, 200)

        actions = list(ActivityLog.objects.order_by("timestamp").values_list("action", "model_name"))
        self.assertIn(("CREATE", "Company"), actions)
        self.assertIn(("CREATE", "Contact"), actions)
        self.assertIn(("UPDATE", "Contact"), actions)
        self.assertIn(("DELETE", "Contact"), actions)

        # Verify list endpoint is accessible and wrapped
        logs = self.client.get("/api/v1/activity-logs/")
        self.assertEqual(logs.status_code, 200)
        self.assertTrue(logs.data["success"])
        self.assertGreaterEqual(logs.data["data"]["count"], 4)
