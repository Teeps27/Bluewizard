"""Views for accounts app."""

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone as django_timezone
from django.db.models import Q
import secrets

from .models import Company, Individual, TeamMember, PhoneNumber, PasswordResetToken
from .serializers import (
    CompanySerializer,
    IndividualSerializer,
    TeamMemberSerializer,
    PhoneNumberSerializer,
    CompanyRegistrationSerializer,
    IndividualRegistrationSerializer,
    LoginSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer
)


class CompanyViewSet(viewsets.ModelViewSet):
    """ViewSet for company accounts."""

    queryset = Company.objects.filter(deleted_at__isnull=True)
    serializer_class = CompanySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Filter companies based on user permissions."""
        user = self.request.user
        # For now, return all active companies
        # Later, filter based on authenticated company/admin
        return Company.objects.filter(deleted_at__isnull=True)

    @action(detail=True, methods=['post'])
    def soft_delete(self, request, pk=None):
        """Soft delete a company (GDPR compliance)."""
        company = self.get_object()
        company.soft_delete()
        return Response({'status': 'Company marked as deleted'})

    @action(detail=True, methods=['post'])
    def generate_verification_token(self, request, pk=None):
        """Generate new verification token for company."""
        company = self.get_object()
        company.generate_verification_token()
        company.save()
        return Response({
            'status': 'Verification token generated',
            'token': company.verification_token
        })

    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search companies by name, email, or location."""
        query = request.query_params.get('q', '')
        if not query:
            return Response({'results': []})

        companies = Company.objects.filter(
            Q(company_name__icontains=query) |
            Q(email__icontains=query) |
            Q(city__icontains=query) |
            Q(state__icontains=query)
        ).filter(deleted_at__isnull=True)

        serializer = self.get_serializer(companies, many=True)
        return Response({'results': serializer.data})


class IndividualViewSet(viewsets.ModelViewSet):
    """ViewSet for individual accounts."""

    queryset = Individual.objects.filter(deleted_at__isnull=True)
    serializer_class = IndividualSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Filter individuals based on user permissions."""
        user = self.request.user
        # For now, return all active individuals
        # Later, filter based on authenticated individual/admin
        return Individual.objects.filter(deleted_at__isnull=True)

    @action(detail=True, methods=['post'])
    def soft_delete(self, request, pk=None):
        """Soft delete an individual (GDPR compliance)."""
        individual = self.get_object()
        individual.soft_delete()
        return Response({'status': 'Individual marked as deleted'})

    @action(detail=True, methods=['post'])
    def generate_verification_token(self, request, pk=None):
        """Generate new verification token for individual."""
        individual = self.get_object()
        individual.generate_verification_token()
        individual.save()
        return Response({
            'status': 'Verification token generated',
            'token': individual.verification_token
        })

    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search individuals by name, email, or location."""
        query = request.query_params.get('q', '')
        if not query:
            return Response({'results': []})

        individuals = Individual.objects.filter(
            Q(full_name__icontains=query) |
            Q(business_name__icontains=query) |
            Q(email__icontains=query) |
            Q(city__icontains=query) |
            Q(state__icontains=query)
        ).filter(deleted_at__isnull=True)

        serializer = self.get_serializer(individuals, many=True)
        return Response({'results': serializer.data})


class TeamMemberViewSet(viewsets.ModelViewSet):
    """ViewSet for team members."""

    queryset = TeamMember.objects.filter(is_active=True)
    serializer_class = TeamMemberSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Filter team members by company."""
        company_id = self.request.query_params.get('company_id')
        queryset = TeamMember.objects.filter(is_active=True)

        if company_id:
            queryset = queryset.filter(company_id=company_id)

        return queryset

    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """Deactivate a team member."""
        team_member = self.get_object()
        team_member.is_active = False
        team_member.save()
        return Response({'status': 'Team member deactivated'})

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate a team member."""
        team_member = self.get_object()
        team_member.is_active = True
        team_member.save()
        return Response({'status': 'Team member activated'})


class PhoneNumberViewSet(viewsets.ModelViewSet):
    """ViewSet for phone numbers."""

    queryset = PhoneNumber.objects.filter(is_active=True)
    serializer_class = PhoneNumberSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Filter phone numbers by company or individual."""
        company_id = self.request.query_params.get('company_id')
        individual_id = self.request.query_params.get('individual_id')

        queryset = PhoneNumber.objects.filter(is_active=True)

        if company_id:
            queryset = queryset.filter(company_id=company_id)
        elif individual_id:
            queryset = queryset.filter(individual_id=individual_id)

        return queryset

    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """Deactivate a phone number."""
        phone = self.get_object()
        phone.is_active = False
        phone.save()
        return Response({'status': 'Phone number deactivated'})

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activate a phone number."""
        phone = self.get_object()
        phone.is_active = True
        phone.save()
        return Response({'status': 'Phone number activated'})


# Authentication Views

class CompanyRegistrationView(APIView):
    """View for company registration."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Register a new company."""
        serializer = CompanyRegistrationSerializer(data=request.data)

        if serializer.is_valid():
            company = serializer.save()

            # TODO: Send verification email via N8N webhook
            # For now, return success response

            return Response({
                'status': 'success',
                'message': 'Company registered successfully. Please check your email to verify.',
                'company_id': company.company_id,
                'email': company.email
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class IndividualRegistrationView(APIView):
    """View for individual registration."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Register a new individual."""
        serializer = IndividualRegistrationSerializer(data=request.data)

        if serializer.is_valid():
            individual = serializer.save()

            # TODO: Send verification email via N8N webhook
            # For now, return success response

            return Response({
                'status': 'success',
                'message': 'Individual registered successfully. Please check your email to verify.',
                'individual_id': individual.individual_id,
                'email': individual.email
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """View for user login."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Authenticate user and return JWT tokens."""
        serializer = LoginSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.validated_data['user']
            user_type = serializer.validated_data['user_type']

            # Generate JWT tokens
            refresh = RefreshToken()
            refresh['user_id'] = user.company_id if user_type == 'company' else user.individual_id
            refresh['user_type'] = user_type
            refresh['email'] = user.email

            return Response({
                'status': 'success',
                'user_type': user_type,
                'user_id': user.company_id if user_type == 'company' else user.individual_id,
                'email': user.email,
                'access_token': str(refresh.access_token),
                'refresh_token': str(refresh),
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class VerifyEmailView(APIView):
    """View for email verification."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Verify email with token."""
        token = request.data.get('token')
        user_type = request.data.get('user_type')

        if not token or not user_type:
            return Response({
                'status': 'error',
                'message': 'Token and user_type required'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Find user by token
        user = None
        if user_type == 'company':
            try:
                user = Company.objects.get(
                    verification_token=token,
                    verification_token_expires__gt=django_timezone.now()
                )
            except Company.DoesNotExist:
                pass
        else:
            try:
                user = Individual.objects.get(
                    verification_token=token,
                    verification_token_expires__gt=django_timezone.now()
                )
            except Individual.DoesNotExist:
                pass

        if not user:
            return Response({
                'status': 'error',
                'message': 'Invalid or expired verification token'
            }, status=status.HTTP_400_BAD_REQUEST)

        # Mark as verified
        user.is_verified = True
        user.verification_token = None
        user.verification_token_expires = None
        user.save()

        return Response({
            'status': 'success',
            'message': 'Email verified successfully'
        }, status=status.HTTP_200_OK)


class PasswordResetRequestView(APIView):
    """View for password reset request."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Request password reset."""
        serializer = PasswordResetRequestSerializer(data=request.data)

        if serializer.is_valid():
            email = serializer.validated_data['email']
            user_type = serializer.validated_data['user_type']

            # Find user
            user = None
            if user_type == 'company':
                try:
                    user = Company.objects.get(email=email)
                except Company.DoesNotExist:
                    # Don't reveal if email exists
                    pass
            else:
                try:
                    user = Individual.objects.get(email=email)
                except Individual.DoesNotExist:
                    # Don't reveal if email exists
                    pass

            if user:
                # Create password reset token using the model's method
                reset_token = PasswordResetToken.create_token(
                    email=email,
                    user_type=user_type
                )

                # TODO: Send password reset email via N8N webhook
                # For now, return success response

            # Always return success to prevent email enumeration
            return Response({
                'status': 'success',
                'message': 'If the email exists, a password reset link has been sent.'
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PasswordResetConfirmView(APIView):
    """View for password reset confirmation."""

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Reset password with token."""
        serializer = PasswordResetConfirmSerializer(data=request.data)

        if serializer.is_valid():
            token = serializer.validated_data['token']
            new_password = serializer.validated_data['password']

            # Find valid token
            try:
                reset_token = PasswordResetToken.objects.get(
                    token=token,
                    expires_at__gt=django_timezone.now(),
                    used=False
                )
            except PasswordResetToken.DoesNotExist:
                return Response({
                    'status': 'error',
                    'message': 'Invalid or expired reset token'
                }, status=status.HTTP_400_BAD_REQUEST)

            # Update password
            import bcrypt

            # Get user by email and user_type
            if reset_token.user_type == 'company':
                try:
                    user = Company.objects.get(email=reset_token.email)
                except Company.DoesNotExist:
                    return Response({
                        'status': 'error',
                        'message': 'User not found'
                    }, status=status.HTTP_400_BAD_REQUEST)
            else:
                try:
                    user = Individual.objects.get(email=reset_token.email)
                except Individual.DoesNotExist:
                    return Response({
                        'status': 'error',
                        'message': 'User not found'
                    }, status=status.HTTP_400_BAD_REQUEST)

            user.password_hash = bcrypt.hashpw(
                new_password.encode('utf-8'),
                bcrypt.gensalt()
            ).decode('utf-8')
            user.save()

            # Mark token as used
            reset_token.used = True
            reset_token.save()

            return Response({
                'status': 'success',
                'message': 'Password reset successfully'
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
