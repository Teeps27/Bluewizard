"""Serializers for calls app."""

from rest_framework import serializers
from .models import CallLog, AuditLog
from appointments.models import Customer
from accounts.models import Company, Individual


class CallLogSerializer(serializers.ModelSerializer):
    """Serializer for call logs."""

    customer_name = serializers.CharField(source='customer.full_name', read_only=True)
    customer_phone = serializers.CharField(source='customer.phone', read_only=True)
    company_name = serializers.CharField(source='company.company_name', read_only=True)
    individual_name = serializers.CharField(source='individual.full_name', read_only=True)

    class Meta:
        model = CallLog
        fields = [
            'call_id', 'call_sid', 'livekit_room_name', 'customer', 'customer_name',
            'customer_phone', 'company', 'company_name', 'individual', 'individual_name',
            'appointment', 'caller_number', 'called_number', 'call_datetime', 'duration',
            'call_recording_url', 'transcript', 'ai_summary', 'outcome',
            'customer_sentiment', 'agent_performance_score', 'follow_up_required',
            'follow_up_notes', 'call_metadata', 'created_at', 'updated_at', 'deleted_at'
        ]
        read_only_fields = [
            'call_id', 'created_at', 'updated_at', 'customer_name',
            'customer_phone', 'company_name', 'individual_name'
        ]

    def validate(self, data):
        """Validate call log data."""
        # Ensure call belongs to either company or individual
        company = data.get('company')
        individual = data.get('individual')

        if company and individual:
            raise serializers.ValidationError(
                "Call can belong to either company or individual, not both"
            )
        if not company and not individual:
            raise serializers.ValidationError(
                "Call must belong to either company or individual"
            )

        return data


class CallLogCreateSerializer(serializers.Serializer):
    """Serializer for creating call logs (used by Livekit agent)."""

    # Call metadata
    call_sid = serializers.CharField(max_length=100, required=False)
    livekit_room_name = serializers.CharField(max_length=255, required=False)
    caller_number = serializers.CharField(max_length=20)
    called_number = serializers.CharField(max_length=20)
    duration = serializers.IntegerField(required=False, default=0)

    # Customer info
    customer_id = serializers.IntegerField(required=False)
    customer_name = serializers.CharField(max_length=255, required=False)
    customer_phone = serializers.CharField(max_length=20, required=False)
    customer_email = serializers.EmailField(required=False)

    # Plumber info
    company_id = serializers.IntegerField(required=False)
    individual_id = serializers.IntegerField(required=False)

    # Appointment reference
    appointment_id = serializers.IntegerField(required=False)

    # Call content
    call_recording_url = serializers.CharField(required=False)
    transcript = serializers.CharField(required=False)
    ai_summary = serializers.CharField(required=False)
    outcome = serializers.CharField(max_length=50, required=False)
    customer_sentiment = serializers.ChoiceField(
        choices=['positive', 'neutral', 'negative'],
        required=False
    )
    agent_performance_score = serializers.IntegerField(required=False)
    follow_up_required = serializers.BooleanField(default=False)
    follow_up_notes = serializers.CharField(required=False)
    call_metadata = serializers.JSONField(required=False)

    def validate(self, data):
        """Validate call log creation data."""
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
        """Create call log with customer."""
        # Get or create customer
        customer_id = validated_data.get('customer_id')
        customer = None

        if customer_id:
            customer = Customer.objects.get(customer_id=customer_id)
        elif validated_data.get('customer_phone'):
            # Try to find existing customer by phone
            customer_phone = validated_data['customer_phone']
            try:
                customer = Customer.objects.get(phone=customer_phone)
            except Customer.DoesNotExist:
                # Create new customer
                customer = Customer.objects.create(
                    full_name=validated_data.get('customer_name', 'Unknown'),
                    phone=customer_phone,
                    email=validated_data.get('customer_email', '')
                )

        # Get company or individual
        company = None
        individual = None

        if validated_data.get('company_id'):
            company = Company.objects.get(company_id=validated_data['company_id'])
        else:
            individual = Individual.objects.get(individual_id=validated_data['individual_id'])

        # Get appointment if provided
        appointment = None
        if validated_data.get('appointment_id'):
            from appointments.models import Appointment
            appointment = Appointment.objects.get(appointment_id=validated_data['appointment_id'])

        # Create call log
        call_log = CallLog.objects.create(
            call_sid=validated_data.get('call_sid', ''),
            livekit_room_name=validated_data.get('livekit_room_name', ''),
            customer=customer,
            company=company,
            individual=individual,
            appointment=appointment,
            caller_number=validated_data['caller_number'],
            called_number=validated_data['called_number'],
            duration=validated_data.get('duration', 0),
            call_recording_url=validated_data.get('call_recording_url', ''),
            transcript=validated_data.get('transcript', ''),
            ai_summary=validated_data.get('ai_summary', ''),
            outcome=validated_data.get('outcome', ''),
            customer_sentiment=validated_data.get('customer_sentiment'),
            agent_performance_score=validated_data.get('agent_performance_score'),
            follow_up_required=validated_data.get('follow_up_required', False),
            follow_up_notes=validated_data.get('follow_up_notes', ''),
            call_metadata=validated_data.get('call_metadata', {})
        )

        return call_log


class AuditLogSerializer(serializers.ModelSerializer):
    """Serializer for audit logs."""

    class Meta:
        model = AuditLog
        fields = [
            'log_id', 'user_type', 'user_id', 'action', 'entity_type', 'entity_id',
            'old_values', 'new_values', 'ip_address', 'user_agent', 'created_at'
        ]
        read_only_fields = ['log_id', 'created_at']


class AuditLogCreateSerializer(serializers.Serializer):
    """Serializer for creating audit logs."""

    user_type = serializers.ChoiceField(
        choices=['company', 'individual', 'customer', 'system']
    )
    user_id = serializers.IntegerField(required=False)
    action = serializers.CharField(max_length=100)
    entity_type = serializers.CharField(max_length=50, required=False)
    entity_id = serializers.IntegerField(required=False)
    old_values = serializers.JSONField(required=False)
    new_values = serializers.JSONField(required=False)
    ip_address = serializers.IPAddressField(required=False)
    user_agent = serializers.CharField(max_length=255, required=False)

    def create(self, validated_data):
        """Create audit log."""
        audit_log = AuditLog.objects.create(
            user_type=validated_data['user_type'],
            user_id=validated_data.get('user_id'),
            action=validated_data['action'],
            entity_type=validated_data.get('entity_type'),
            entity_id=validated_data.get('entity_id'),
            old_values=validated_data.get('old_values', {}),
            new_values=validated_data.get('new_values', {}),
            ip_address=validated_data.get('ip_address', ''),
            user_agent=validated_data.get('user_agent', '')
        )

        return audit_log
