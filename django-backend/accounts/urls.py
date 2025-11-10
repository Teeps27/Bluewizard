"""URL configuration for accounts app."""

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    CompanyViewSet,
    IndividualViewSet,
    TeamMemberViewSet,
    PhoneNumberViewSet,
    CompanyRegistrationView,
    IndividualRegistrationView,
    LoginView,
    VerifyEmailView,
    PasswordResetRequestView,
    PasswordResetConfirmView
)

# Create router for ViewSets
router = DefaultRouter()
router.register(r'companies', CompanyViewSet, basename='company')
router.register(r'individuals', IndividualViewSet, basename='individual')
router.register(r'team-members', TeamMemberViewSet, basename='team-member')
router.register(r'phone-numbers', PhoneNumberViewSet, basename='phone-number')

# URL patterns
urlpatterns = [
    # Authentication endpoints
    path('auth/register/company', CompanyRegistrationView.as_view(), name='register-company'),
    path('auth/register/individual', IndividualRegistrationView.as_view(), name='register-individual'),
    path('auth/login', LoginView.as_view(), name='login'),
    path('auth/verify-email', VerifyEmailView.as_view(), name='verify-email'),
    path('auth/password-reset/request', PasswordResetRequestView.as_view(), name='password-reset-request'),
    path('auth/password-reset/confirm', PasswordResetConfirmView.as_view(), name='password-reset-confirm'),

    # Include router URLs
    path('', include(router.urls)),
]
