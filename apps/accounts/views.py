from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken

from apps.core.utils.response import api_response

from .serializers import LoginSerializer, token_pair_for_user
from .models import JwtFootprint
from .models import User


def _client_ip(request) -> str | None:
    xff = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if xff:
        return xff.split(",")[0].strip() or None
    return request.META.get("REMOTE_ADDR") or None


def _log_jwt_footprint(*, request, user, event: str, token_type: str, jti: str = "") -> None:
    try:
        JwtFootprint.objects.create(
            user=user,
            organization=getattr(user, "organization", None),
            event=event,
            token_type=token_type,
            jti=jti or "",
            ip_address=_client_ip(request),
            user_agent=request.META.get("HTTP_USER_AGENT", "")[:2000],
            path=(request.path or "")[:255],
        )
    except Exception:
        # Never block auth flows because of auditing.
        return


class LoginView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        tokens = token_pair_for_user(user)
        try:
            refresh = RefreshToken(tokens["refresh"])
            access = AccessToken(tokens["access"])
            _log_jwt_footprint(
                request=request,
                user=user,
                event=JwtFootprint.Event.ISSUED,
                token_type=JwtFootprint.TokenType.REFRESH,
                jti=str(refresh.get("jti", "")),
            )
            _log_jwt_footprint(
                request=request,
                user=user,
                event=JwtFootprint.Event.ISSUED,
                token_type=JwtFootprint.TokenType.ACCESS,
                jti=str(access.get("jti", "")),
            )
        except Exception:
            pass
        return api_response(success=True, data=tokens, message="Login successful")


class RefreshView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        serializer = TokenRefreshSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # Serializer returns 'access' and (when ROTATE_REFRESH_TOKENS=True) 'refresh'.
        try:
            user = None
            incoming_refresh = request.data.get("refresh")
            if incoming_refresh:
                try:
                    incoming_token = RefreshToken(incoming_refresh)
                    user_id = incoming_token.get("user_id")
                    if user_id is not None:
                        user = User.objects.filter(id=user_id).first()
                except Exception:
                    user = None

            refresh_str = serializer.validated_data.get("refresh")
            access_str = serializer.validated_data.get("access")
            if refresh_str:
                refresh = RefreshToken(refresh_str)
                _log_jwt_footprint(
                    request=request,
                    user=user,
                    event=JwtFootprint.Event.REFRESHED,
                    token_type=JwtFootprint.TokenType.REFRESH,
                    jti=str(refresh.get("jti", "")),
                )
            if access_str:
                access = AccessToken(access_str)
                _log_jwt_footprint(
                    request=request,
                    user=user,
                    event=JwtFootprint.Event.REFRESHED,
                    token_type=JwtFootprint.TokenType.ACCESS,
                    jti=str(access.get("jti", "")),
                )
        except Exception:
            pass
        return api_response(success=True, data=serializer.validated_data, message="Token refreshed")


class LogoutView(APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        refresh = request.data.get("refresh")
        if not refresh:
            return api_response(
                success=False,
                data=None,
                message="Missing refresh token",
                errors={"refresh": ["This field is required."]},
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        try:
            token = RefreshToken(refresh)
            try:
                _log_jwt_footprint(
                    request=request,
                    user=request.user if getattr(request, "user", None) and request.user.is_authenticated else None,
                    event=JwtFootprint.Event.LOGOUT,
                    token_type=JwtFootprint.TokenType.REFRESH,
                    jti=str(token.get("jti", "")),
                )
            except Exception:
                pass
            token.blacklist()
        except Exception:
            return api_response(
                success=False,
                data=None,
                message="Invalid refresh token",
                errors={"refresh": ["Invalid token."]},
                status_code=status.HTTP_400_BAD_REQUEST,
            )
        return api_response(success=True, data=None, message="Logged out")
