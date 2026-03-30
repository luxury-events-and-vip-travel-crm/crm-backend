from django.db import models

from apps.accounts.models import Organization
from apps.core.managers import TenantManager
from apps.core.models import CreatedAtModel, SoftDeleteModel, UUIDModel


class Company(UUIDModel, CreatedAtModel, SoftDeleteModel):
    organization = models.ForeignKey(Organization, on_delete=models.PROTECT, related_name="companies")
    name = models.CharField(max_length=255)
    industry = models.CharField(max_length=255, blank=True, default="")
    country = models.CharField(max_length=255, blank=True, default="")
    logo = models.ImageField(upload_to="company-logos/", blank=True, null=True)

    objects = TenantManager()

    def __str__(self):
        return self.name


class Contact(UUIDModel, CreatedAtModel, SoftDeleteModel):
    organization = models.ForeignKey(Organization, on_delete=models.PROTECT, related_name="contacts")
    company = models.ForeignKey(Company, on_delete=models.PROTECT, related_name="contacts")
    full_name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=50, blank=True, default="")
    role = models.CharField(max_length=255, blank=True, default="")

    objects = TenantManager()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["company", "email"], name="unique_email_per_company")
        ]

    def __str__(self):
        return self.full_name
