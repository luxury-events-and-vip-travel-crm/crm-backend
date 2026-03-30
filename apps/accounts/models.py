import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


class Organization(models.Model):
    class SubscriptionPlan(models.TextChoices):
        BASIC = "Basic"
        PRO = "Pro"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    subscription_plan = models.CharField(
        max_length=20, choices=SubscriptionPlan.choices, default=SubscriptionPlan.BASIC
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "Admin"
        MANAGER = "Manager"
        STAFF = "Staff"

    organization = models.ForeignKey(
        Organization, on_delete=models.PROTECT, related_name="users", null=True, blank=True
    )
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STAFF)
    is_deleted = models.BooleanField(default=False)


class JwtFootprint(models.Model):
    class Event(models.TextChoices):
        ISSUED = "ISSUED"
        REFRESHED = "REFRESHED"
        LOGOUT = "LOGOUT"

    class TokenType(models.TextChoices):
        ACCESS = "access"
        REFRESH = "refresh"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="jwt_footprints")
    organization = models.ForeignKey(
        Organization, on_delete=models.SET_NULL, null=True, blank=True, related_name="jwt_footprints"
    )
    event = models.CharField(max_length=16, choices=Event.choices)
    token_type = models.CharField(max_length=16, choices=TokenType.choices)
    jti = models.CharField(max_length=255, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    path = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["created_at"]),
            models.Index(fields=["event"]),
            models.Index(fields=["token_type"]),
            models.Index(fields=["jti"]),
        ]
