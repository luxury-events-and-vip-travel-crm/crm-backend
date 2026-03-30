import django_filters

from .models import Company, Contact


class CompanyFilter(django_filters.FilterSet):
    industry = django_filters.CharFilter(field_name="industry", lookup_expr="iexact")
    is_deleted = django_filters.BooleanFilter(field_name="is_deleted")

    class Meta:
        model = Company
        fields = ["industry", "is_deleted"]


class ContactFilter(django_filters.FilterSet):
    is_deleted = django_filters.BooleanFilter(field_name="is_deleted")

    class Meta:
        model = Contact
        fields = ["is_deleted"]
