from rest_framework import generics

from apps.core.viewsets import ApiResponseMixin

from .models import ActivityLog
from .serializers import ActivityLogSerializer


class ActivityLogListView(ApiResponseMixin, generics.ListAPIView):
    serializer_class = ActivityLogSerializer
    search_fields = ["model_name", "object_id", "user__username"]

    def get_queryset(self):
        return ActivityLog.objects.all().order_by("-timestamp")
