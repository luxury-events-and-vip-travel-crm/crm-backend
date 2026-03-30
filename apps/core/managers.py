from django.db import models

from .tenancy import get_current_org_id


class TenantQuerySet(models.QuerySet):
    """QuerySet that is always scoped to the current organization."""

    def for_current_tenant(self):
        org_id = get_current_org_id()
        if not org_id:
            return self.none()
        return self.filter(organization_id=org_id)


class TenantManager(models.Manager.from_queryset(TenantQuerySet)):
    def get_queryset(self):
        qs = super().get_queryset()
        org_id = get_current_org_id()
        if not org_id:
            return qs.none()
        return qs.filter(organization_id=org_id)
