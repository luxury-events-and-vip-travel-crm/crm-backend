from django.db.models import Q
from rest_framework import generics, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

from apps.core.pagination import StandardResultsSetPagination
from apps.core.permissions import IsAdminRole, IsManagerOrAbove
from apps.core.utils.response import api_response
from apps.core.viewsets import ApiResponseMixin, TenantModelViewSet

from .filters import CompanyFilter, ContactFilter
from .models import Company, Contact
from .serializers import CompanySerializer, ContactSerializer


class CompanyViewSet(TenantModelViewSet):
    serializer_class = CompanySerializer
    filterset_class = CompanyFilter
    search_fields = ["name"]

    def get_queryset(self):
        return Company.objects.all().order_by("-created_at")

    def get_permissions(self):
        if self.action == "contacts" and self.request.method.upper() == "POST":
            return [IsManagerOrAbove()]
        return super().get_permissions()

    @action(detail=True, methods=["get", "post"], url_path="contacts")
    def contacts(self, request, *args, **kwargs):
        company = self.get_object()

        if request.method.lower() == "post":
            serializer = ContactSerializer(data=request.data, context={"request": request})
            serializer.is_valid(raise_exception=True)
            serializer.save(organization=request.organization, company=company)
            return api_response(
                success=True,
                data=ContactSerializer(serializer.instance).data,
                message="Created",
                status_code=status.HTTP_201_CREATED,
            )

        qs = Contact.objects.filter(company=company)
        qs = ContactFilter(request.GET, queryset=qs).qs
        if "is_deleted" not in request.query_params:
            qs = qs.filter(is_deleted=False)

        search = request.query_params.get("search")
        if search:
            qs = qs.filter(Q(full_name__icontains=search) | Q(email__icontains=search))

        paginator = StandardResultsSetPagination()
        page = paginator.paginate_queryset(qs.order_by("-created_at"), request)
        data = ContactSerializer(page, many=True).data
        return paginator.get_paginated_response(data)


class ContactDetailView(ApiResponseMixin, generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ContactSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Contact.objects.all().select_related("company")

    def get_permissions(self):
        method = self.request.method.upper()
        if method == "DELETE":
            return [IsAdminRole()]
        if method in {"PUT", "PATCH"}:
            return [IsManagerOrAbove()]
        return [IsAuthenticated()]

    def perform_destroy(self, instance):
        if hasattr(instance, "is_deleted"):
            instance.is_deleted = True
            instance.save(update_fields=["is_deleted"])
            return
        super().perform_destroy(instance)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return api_response(
            success=True,
            data=None,
            message="Deleted",
            status_code=status.HTTP_200_OK,
        )
