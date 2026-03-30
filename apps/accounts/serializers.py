from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(username=attrs.get("username"), password=attrs.get("password"))
        if not user or not user.is_active or getattr(user, "is_deleted", False):
            raise serializers.ValidationError({"detail": "Invalid credentials"})
        if not user.organization_id:
            raise serializers.ValidationError({"detail": "User has no organization"})
        attrs["user"] = user
        return attrs


def token_pair_for_user(user: User) -> dict:
    refresh = RefreshToken.for_user(user)
    return {"refresh": str(refresh), "access": str(refresh.access_token)}
