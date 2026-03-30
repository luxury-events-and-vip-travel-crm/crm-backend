from rest_framework.test import APITestCase

from apps.accounts.models import Organization, User
from apps.crm.models import Company, Contact


def login_and_get_access(client, username: str, password: str) -> str:
    resp = client.post(
        "/api/v1/auth/login/",
        {"username": username, "password": password},
        format="json",
    )
    assert resp.status_code == 200, resp.data
    assert resp.data["success"] is True
    return resp.data["data"]["access"]


class TenantAndRbacApiTests(APITestCase):
    def setUp(self):
        self.org_a = Organization.objects.create(name="Org A", subscription_plan="Basic")
        self.org_b = Organization.objects.create(name="Org B", subscription_plan="Pro")

        self.admin_a = User.objects.create(username="admin_a", organization=self.org_a, role="Admin")
        self.admin_a.set_password("pass")
        self.admin_a.save(update_fields=["password"])

        self.manager_a = User.objects.create(username="manager_a", organization=self.org_a, role="Manager")
        self.manager_a.set_password("pass")
        self.manager_a.save(update_fields=["password"])

        self.staff_a = User.objects.create(username="staff_a", organization=self.org_a, role="Staff")
        self.staff_a.set_password("pass")
        self.staff_a.save(update_fields=["password"])

        self.admin_b = User.objects.create(username="admin_b", organization=self.org_b, role="Admin")
        self.admin_b.set_password("pass")
        self.admin_b.save(update_fields=["password"])

    def test_staff_cannot_create_company(self):
        access = login_and_get_access(self.client, "staff_a", "pass")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

        resp = self.client.post(
            "/api/v1/companies/",
            {"name": "Acme"},
            format="json",
        )
        self.assertEqual(resp.status_code, 403)

    def test_manager_can_create_company_and_tenant_isolated(self):
        access_a = login_and_get_access(self.client, "manager_a", "pass")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_a}")

        create = self.client.post(
            "/api/v1/companies/",
            {"name": "Acme", "industry": "SaaS", "country": "US"},
            format="json",
        )
        self.assertEqual(create.status_code, 201)
        self.assertTrue(create.data["success"])
        company_id = create.data["data"]["id"]

        list_a = self.client.get("/api/v1/companies/", format="json")
        self.assertEqual(list_a.status_code, 200)
        self.assertTrue(list_a.data["success"])
        self.assertEqual(list_a.data["data"]["count"], 1)

        # Org B should not see Org A's company
        self.client.credentials()
        access_b = login_and_get_access(self.client, "admin_b", "pass")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_b}")

        list_b = self.client.get("/api/v1/companies/", format="json")
        self.assertEqual(list_b.status_code, 200)
        self.assertEqual(list_b.data["data"]["count"], 0)

        detail_b = self.client.get(f"/api/v1/companies/{company_id}/", format="json")
        self.assertEqual(detail_b.status_code, 404)

    def test_nested_contacts_rbac_and_detail_permissions(self):
        # Create a company as manager
        access_mgr = login_and_get_access(self.client, "manager_a", "pass")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_mgr}")
        create_company = self.client.post(
            "/api/v1/companies/",
            {"name": "Acme"},
            format="json",
        )
        company_id = create_company.data["data"]["id"]

        # Staff cannot create nested contact
        self.client.credentials()
        access_staff = login_and_get_access(self.client, "staff_a", "pass")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_staff}")
        denied = self.client.post(
            f"/api/v1/companies/{company_id}/contacts/",
            {"full_name": "Bob", "email": "bob@example.com"},
            format="json",
        )
        self.assertEqual(denied.status_code, 403)

        # Manager can create
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_mgr}")
        created = self.client.post(
            f"/api/v1/companies/{company_id}/contacts/",
            {"full_name": "Bob", "email": "bob@example.com"},
            format="json",
        )
        self.assertEqual(created.status_code, 201)
        contact_id = created.data["data"]["id"]

        # Manager can update
        updated = self.client.patch(
            f"/api/v1/contacts/{contact_id}/",
            {"role": "CTO"},
            format="json",
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.data["data"]["role"], "CTO")

        # Manager cannot delete (Admin-only)
        denied_del = self.client.delete(f"/api/v1/contacts/{contact_id}/")
        self.assertEqual(denied_del.status_code, 403)

        # Admin can delete
        self.client.credentials()
        access_admin = login_and_get_access(self.client, "admin_a", "pass")
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access_admin}")
        deleted = self.client.delete(f"/api/v1/contacts/{contact_id}/")
        self.assertEqual(deleted.status_code, 200)
        self.assertTrue(deleted.data["success"])

        # Ensure it is soft-deleted
        self.assertTrue(Contact.objects.filter(id=contact_id).exists())
        self.assertTrue(Contact.objects.get(id=contact_id).is_deleted)
