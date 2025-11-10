"""Serializers for appointments app."""

from rest_framework import serializers
from .models import Customer, Appointment
from accounts.models import Company, Individual, TeamMember


class CustomerSerializer(serializers.ModelSerializer):
    """Serializer for customers."""

    class Meta:
        model = Customer
        fields = [
            'customer_id', 'full_name', 'email', 'phone', 'address', 'city',
            'state', 'zip_code', 'country', 'preferences',
            'communication_preferences', 'loyalty_status', 'lifetime_value',
            'notes', 'gdpr_consent', 'gdpr_consent_date', 'created_at',
            'updated_at', 'last_contact'
        ]
        read_only_fields = [
            'customer_id', 'lifetime_value', 'loyalty_status',
            'created_at', 'updated_at'
        ]


class AppointmentSerializer(serializers.ModelSerializer):
    """Serializer for appointments."""

    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    customer_phone = serializers.CharField(source='customer.phone', read_only=True)
    company_name = serializers.CharField(source='company.company_name', read_only=True)
    individual_name = serializers.CharField(source='individual.full_name', read_only=True)
    technician_name = serializers.CharField(source='assigned_technician.full_name', read_only=True)

    class Meta:
        model = Appointment
        fields = [
            'appointment_id', 'confirmation_number', 'customer', 'customer_name',
            'customer_phone', 'company', 'company_name', 'individual',
            'individual_name', 'assigned_technician', 'technician_name',
            'service_type', 'job_type', 'urgency_level', 'scheduled_datetime',
            'estimated_duration', 'actual_duration', 'service_address',
            'job_description', 'special_instructions', 'estimated_cost',
            'actual_cost', 'status', 'cancellation_reason', 'completion_notes',
            'customer_rating', 'customer_feedback', 'created_at', 'updated_at',
            'completed_at', 'cancelled_at'
        ]
        read_only_fields = [
            'appointment_id', 'confirmation_number', 'created_at',
            'updated_at', 'customer_name', 'customer_phone', 'company_name',
            'individual_name', 'technician_name'
        ]

    def validate(self, data):
        """Validate appointment data."""
        # Ensure appointment belongs to either company or individual
        company = data.get('company')
        individual = data.get('individual')

        if company and individual:
            raise serializers.ValidationError(
                "Appointment can belong to either company or individual, not both"
            )
        if not company and not individual:
            raise serializers.ValidationError(
                "Appointment must belong to either company or individual"
            )

        # If assigned technician, ensure they belong to the company
        technician = data.get('assigned_technician')
        if technician and company:
            if technician.company != company:
                raise serializers.ValidationError(
                    "Technician must belong to the specified company"
                )

        return data


class AppointmentCreateSerializer(serializers.Serializer):
    """Serializer for creating appointments via API."""

    # Customer info (can be existing customer_id or new customer data)
    customer_id = serializers.IntegerField(required=False)
    customer_name = serializers.CharField(max_length=255, required=False)
    customer_phone = serializers.CharField(max_length=20, required=False)
    customer_email = serializers.EmailField(required=False)
    customer_address = serializers.CharField(required=False)

    # Service info
    company_id = serializers.IntegerField(required=False)
    individual_id = serializers.IntegerField(required=False)
    service_type = serializers.CharField(max_length=50)
    job_type = serializers.ChoiceField(
        choices=['emergency', 'repairing', 'standard', 'installation', 'maintenance'],
        default='standard'
    )
    urgency_level = serializers.ChoiceField(
        choices=['emergency', 'urgent', 'standard'],
        default='standard'
    )
    scheduled_datetime = serializers.DateTimeField()
    estimated_duration = serializers.IntegerField(default=60)
    service_address = serializers.CharField()
    job_description = serializers.CharField(required=False)
    special_instructions = serializers.CharField(required=False)

    def validate(self, data):
        """Validate appointment creation data."""
        # Check either customer_id or customer info provided
        if not data.get('customer_id'):
            if not all([
                data.get('customer_name'),
                data.get('customer_phone'),
                data.get('customer_address')
            ]):
                raise serializers.ValidationError(
                    "Either customer_id or full customer details required"
                )

        # Check company or individual provided
        if not data.get('company_id') and not data.get('individual_id'):
            raise serializers.ValidationError(
                "Either company_id or individual_id required"
            )

        if data.get('company_id') and data.get('individual_id'):
            raise serializers.ValidationError(
                "Provide either company_id or individual_id, not both"
            )

        return data

    def create(self, validated_data):
        """Create appointment with customer."""
        # Get or create customer
        customer_id = validated_data.get('customer_id')

        if customer_id:
            customer = Customer.objects.get(customer_id=customer_id)
        else:
            # Create new customer
            customer = Customer.objects.create(
                full_name=validated_data['customer_name'],
                phone=validated_data['customer_phone'],
                email=validated_data.get('customer_email', ''),
                address=validated_data['customer_address']
            )

        # Get company or individual
        company = None
        individual = None

        if validated_data.get('company_id'):
            company = Company.objects.get(company_id=validated_data['company_id'])
        else:
            individual = Individual.objects.get(individual_id=validated_data['individual_id'])

        # Create appointment
        appointment = Appointment.objects.create(
            customer=customer,
            company=company,
            individual=individual,
            service_type=validated_data['service_type'],
            job_type=validated_data.get('job_type', 'standard'),
            urgency_level=validated_data.get('urgency_level', 'standard'),
            scheduled_datetime=validated_data['scheduled_datetime'],
            estimated_duration=validated_data.get('estimated_duration', 60),
            service_address=validated_data['service_address'],
            job_description=validated_data.get('job_description', ''),
            special_instructions=validated_data.get('special_instructions', '')
        )

        return appointment
