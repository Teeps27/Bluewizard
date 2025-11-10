"""Serializers for accounts app."""

from rest_framework import serializers
from django.contrib.auth.hashers import make_password
import bcrypt
from .models import Company, Individual, TeamMember, PhoneNumber, PasswordResetToken


class PhoneNumberSerializer(serializers.ModelSerializer):
    """Serializer for phone numbers."""

    class Meta:
        model = PhoneNumber
        fields = [
            'phone_id', 'phone_number', 'phone_type', 'twilio_sid',
            'sip_trunk_sid', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['phone_id', 'created_at', 'updated_at']


class TeamMemberSerializer(serializers.ModelSerializer):
    """Serializer for team members."""

    class Meta:
        model = TeamMember
        fields = [
            'member_id', 'company', 'full_name', 'email', 'phone', 'role',
            'skills', 'certifications', 'license_number', 'hire_date',
            'availability_schedule', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['member_id', 'created_at', 'updated_at']


class CompanySerializer(serializers.ModelSerializer):
    """Serializer for company accounts."""

    phone_numbers = PhoneNumberSerializer(many=True, read_only=True)
    team_members = TeamMemberSerializer(many=True, read_only=True)
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = Company
        fields = [
            'company_id', 'company_name', 'registration_number', 'address',
            'city', 'state', 'zip_code', 'country', 'service_areas',
            'business_hours', 'timezone', 'emergency_services_available',
            'base_service_rate', 'warranty_period', 'email', 'password',
            'is_verified', 'subscription_plan', 'status', 'phone_numbers',
            'team_members', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'company_id', 'is_verified', 'created_at', 'updated_at',
            'phone_numbers', 'team_members'
        ]
        extra_kwargs = {
            'password_hash': {'write_only': True}
        }

    def create(self, validated_data):
        """Create company with hashed password."""
        password = validated_data.pop('password', None)
        company = Company(**validated_data)

        if password:
            # Hash password with bcrypt
            company.password_hash = bcrypt.hashpw(
                password.encode('utf-8'),
                bcrypt.gensalt()
            ).decode('utf-8')

        company.save()
        return company

    def update(self, instance, validated_data):
        """Update company, handle password separately."""
        password = validated_data.pop('password', None)

        if password:
            instance.password_hash = bcrypt.hashpw(
                password.encode('utf-8'),
                bcrypt.gensalt()
            ).decode('utf-8')

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance


class IndividualSerializer(serializers.ModelSerializer):
    """Serializer for individual accounts."""

    phone_numbers = PhoneNumberSerializer(many=True, read_only=True)
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = Individual
        fields = [
            'individual_id', 'full_name', 'business_name', 'license_number',
            'years_of_experience', 'service_address', 'city', 'state',
            'zip_code', 'country', 'service_areas', 'working_hours', 'timezone',
            'specializations', 'emergency_available', 'base_rate', 'hourly_rate',
            'warranty_period', 'email', 'password', 'phone', 'is_verified',
            'insurance_info', 'certifications', 'status', 'phone_numbers',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'individual_id', 'is_verified', 'created_at', 'updated_at',
            'phone_numbers'
        ]
        extra_kwargs = {
            'password_hash': {'write_only': True}
        }

    def create(self, validated_data):
        """Create individual with hashed password."""
        password = validated_data.pop('password', None)
        individual = Individual(**validated_data)

        if password:
            individual.password_hash = bcrypt.hashpw(
                password.encode('utf-8'),
                bcrypt.gensalt()
            ).decode('utf-8')

        individual.save()
        return individual

    def update(self, instance, validated_data):
        """Update individual, handle password separately."""
        password = validated_data.pop('password', None)

        if password:
            instance.password_hash = bcrypt.hashpw(
                password.encode('utf-8'),
                bcrypt.gensalt()
            ).decode('utf-8')

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()
        return instance


class CompanyRegistrationSerializer(serializers.Serializer):
    """Serializer for company registration."""

    company_name = serializers.CharField(max_length=255)
    address = serializers.CharField()
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    city = serializers.CharField(max_length=100, required=False)
    state = serializers.CharField(max_length=50, required=False)
    zip_code = serializers.CharField(max_length=20, required=False)

    def validate_email(self, value):
        """Check if email already exists."""
        if Company.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered.")
        return value

    def create(self, validated_data):
        """Create and return new company."""
        password = validated_data.pop('password')
        company = Company(**validated_data)
        company.password_hash = bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt()
        ).decode('utf-8')
        company.generate_verification_token()
        company.save()
        return company


class IndividualRegistrationSerializer(serializers.Serializer):
    """Serializer for individual registration."""

    full_name = serializers.CharField(max_length=255)
    service_address = serializers.CharField()
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    phone = serializers.CharField(max_length=20, required=False)
    city = serializers.CharField(max_length=100, required=False)
    state = serializers.CharField(max_length=50, required=False)
    zip_code = serializers.CharField(max_length=20, required=False)

    def validate_email(self, value):
        """Check if email already exists."""
        if Individual.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already registered.")
        return value

    def create(self, validated_data):
        """Create and return new individual."""
        password = validated_data.pop('password')
        individual = Individual(**validated_data)
        individual.password_hash = bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt()
        ).decode('utf-8')
        individual.generate_verification_token()
        individual.save()
        return individual


class LoginSerializer(serializers.Serializer):
    """Serializer for login."""

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    user_type = serializers.ChoiceField(choices=['company', 'individual'])

    def validate(self, data):
        """Validate login credentials."""
        email = data.get('email')
        password = data.get('password')
        user_type = data.get('user_type')

        # Get user based on type
        if user_type == 'company':
            try:
                user = Company.objects.get(email=email)
            except Company.DoesNotExist:
                raise serializers.ValidationError("Invalid credentials")
        else:
            try:
                user = Individual.objects.get(email=email)
            except Individual.DoesNotExist:
                raise serializers.ValidationError("Invalid credentials")

        # Verify password
        if not bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
            raise serializers.ValidationError("Invalid credentials")

        # Check if verified
        if not user.is_verified:
            raise serializers.ValidationError("Email not verified")

        # Check if active
        if user.status != 'active':
            raise serializers.ValidationError("Account is not active")

        data['user'] = user
        return data


class PasswordResetRequestSerializer(serializers.Serializer):
    """Serializer for password reset request."""

    email = serializers.EmailField()
    user_type = serializers.ChoiceField(choices=['company', 'individual'])


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Serializer for password reset confirmation."""

    token = serializers.CharField()
    password = serializers.CharField(write_only=True, min_length=8)
