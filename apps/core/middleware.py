from django.utils.deprecation import MiddlewareMixin

from .tenancy import (
    reset_current_org_id,
    reset_current_user_id,
    set_current_org_id,
    set_current_user_id,
)


class TenantMiddleware(MiddlewareMixin):
    """Attach organization to request and set context vars for tenant filtering."""

    def process_request(self, request):
        org_token = set_current_org_id(None)
        user_token = set_current_user_id(None)
        request._tenant_org_token = org_token
        request._tenant_user_token = user_token

        user = getattr(request, "user", None)
        if user and user.is_authenticated:
            request.organization = user.organization
            set_current_org_id(str(user.organization_id))
            set_current_user_id(user.id)
        else:
            request.organization = None

    def process_response(self, request, response):
        token = getattr(request, "_tenant_org_token", None)
        if token is not None:
            reset_current_org_id(token)
        token = getattr(request, "_tenant_user_token", None)
        if token is not None:
            reset_current_user_id(token)
        return response
