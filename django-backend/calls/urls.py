"""URL configuration for calls app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    CallLogViewSet,
    AuditLogViewSet,
    CreateAuditLogView
)

# Create router for ViewSets
router = DefaultRouter()
router.register(r'call-logs', CallLogViewSet, basename='call-log')
router.register(r'audit-logs', AuditLogViewSet, basename='audit-log')

# URL patterns
urlpatterns = [
    # Audit log creation endpoint
    path('audit-logs/create', CreateAuditLogView.as_view(), name='create-audit-log'),

    # Include router URLs
    path('', include(router.urls)),
]
