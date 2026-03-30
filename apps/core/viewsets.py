from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .permissions import IsAdminRole, IsManagerOrAbove
from .utils.response import api_response


class ApiResponseMixin:
    """Ensure every DRF Response matches the required envelope format."""

    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        if not isinstance(response, Response):
            return response

        if isinstance(response.data, dict) and {"success", "data", "message", "errors"}.issubset(
            response.data.keys()
        ):
            return response

        ok = 200 <= response.status_code < 400
        if ok:
            response.data = {
                "success": True,
                "data": response.data,
                "message": "",
                "errors": {},
            }
        else:
            response.data = {
                "success": False,
                "data": None,
                "message": "Request failed",
                "errors": response.data,
            }
        return response


class ActionPermissionMixin:
    def get_permissions(self):
        if self.action in {"destroy"}:
            permission_classes = [IsAdminRole]
        elif self.action in {"create", "update", "partial_update"}:
            permission_classes = [IsManagerOrAbove]
        else:
            permission_classes = [IsAuthenticated]
        return [p() for p in permission_classes]


class SoftDeleteDefaultFilterMixin:
    """Applies is_deleted=false by default for list endpoints."""

    def filter_queryset(self, queryset):
        queryset = super().filter_queryset(queryset)
        if hasattr(queryset.model, "is_deleted") and "is_deleted" not in self.request.query_params:
            queryset = queryset.filter(is_deleted=False)
        return queryset


class TenantModelViewSet(
    ApiResponseMixin, SoftDeleteDefaultFilterMixin, ActionPermissionMixin, viewsets.ModelViewSet
):
    """Base tenant-safe viewset."""

    def perform_create(self, serializer):
        org = getattr(self.request, "organization", None)
        if org and "organization" in serializer.fields:
            serializer.save(organization=org)
        else:
            serializer.save()

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if hasattr(instance, "is_deleted"):
            instance.is_deleted = True
            instance.save(update_fields=["is_deleted"])
            return api_response(success=True, data=None, message="Deleted", status_code=status.HTTP_200_OK)
        return super().destroy(request, *args, **kwargs)
