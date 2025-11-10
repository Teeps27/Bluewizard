"""URL configuration for appointments app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    CustomerViewSet,
    AppointmentViewSet
)

# Create router for ViewSets
router = DefaultRouter()
router.register(r'customers', CustomerViewSet, basename='customer')
router.register(r'appointments', AppointmentViewSet, basename='appointment')

# URL patterns
urlpatterns = [
    # Include router URLs
    path('', include(router.urls)),
]
