from django.urls import include, path
from rest_framework.routers import SimpleRouter

from .views import CompanyViewSet, ContactDetailView

router = SimpleRouter()
router.register(r"companies", CompanyViewSet, basename="companies")

urlpatterns = [
	path("", include(router.urls)),
	path("contacts/<uuid:pk>/", ContactDetailView.as_view(), name="contact-detail"),
]
