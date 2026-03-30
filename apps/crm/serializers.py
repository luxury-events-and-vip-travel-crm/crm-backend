from rest_framework import serializers

from .models import Company, Contact


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = [
            "id",
            "organization",
            "name",
            "industry",
            "country",
            "logo",
            "is_deleted",
            "created_at",
        ]
        read_only_fields = ["id", "organization", "created_at"]


class ContactSerializer(serializers.ModelSerializer):
    def validate_company(self, company: Company):
        request = self.context.get("request")
        org = getattr(request, "organization", None) if request else None
        if org and company.organization_id != org.id:
            raise serializers.ValidationError("Company must belong to your organization")
        return company

    class Meta:
        model = Contact
        fields = [
            "id",
            "organization",
            "company",
            "full_name",
            "email",
            "phone",
            "role",
            "is_deleted",
            "created_at",
        ]
        read_only_fields = ["id", "organization", "created_at"]
        extra_kwargs = {
            "company": {"required": False},
        }
