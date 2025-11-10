"""Admin configuration for appointments app."""

from django.contrib import admin
from .models import Customer, Appointment


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    """Admin interface for Customer model."""

    list_display = ['customer_id', 'full_name', 'email', 'phone', 'city', 'state', 'loyalty_status', 'created_at']
    list_filter = ['loyalty_status', 'gdpr_consent', 'created_at', 'city', 'state']
    search_fields = ['full_name', 'email', 'phone', 'address', 'city', 'state']
    readonly_fields = ['customer_id', 'lifetime_value', 'loyalty_status', 'created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('customer_id', 'full_name', 'email', 'phone')
        }),
        ('Address', {
            'fields': ('address', 'city', 'state', 'zip_code', 'country')
        }),
        ('Preferences', {
            'fields': ('preferences', 'communication_preferences')
        }),
        ('Customer Value', {
            'fields': ('loyalty_status', 'lifetime_value')
        }),
        ('GDPR Compliance', {
            'fields': ('gdpr_consent', 'gdpr_consent_date')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'last_contact')
        }),
    )


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    """Admin interface for Appointment model."""

    list_display = ['appointment_id', 'confirmation_number', 'customer', 'company', 'individual', 'service_type', 'scheduled_datetime', 'status', 'urgency_level']
    list_filter = ['status', 'urgency_level', 'job_type', 'service_type', 'scheduled_datetime', 'created_at']
    search_fields = ['confirmation_number', 'customer__full_name', 'customer__phone', 'company__company_name', 'individual__full_name', 'service_address']
    readonly_fields = ['appointment_id', 'confirmation_number', 'created_at', 'updated_at']
    date_hierarchy = 'scheduled_datetime'
    fieldsets = (
        ('Basic Information', {
            'fields': ('appointment_id', 'confirmation_number', 'customer')
        }),
        ('Service Provider', {
            'fields': ('company', 'individual', 'assigned_technician')
        }),
        ('Service Details', {
            'fields': ('service_type', 'job_type', 'urgency_level', 'job_description', 'special_instructions')
        }),
        ('Scheduling', {
            'fields': ('scheduled_datetime', 'estimated_duration', 'actual_duration')
        }),
        ('Location', {
            'fields': ('service_address',)
        }),
        ('Pricing', {
            'fields': ('estimated_cost', 'actual_cost')
        }),
        ('Status & Tracking', {
            'fields': ('status', 'cancellation_reason', 'completion_notes')
        }),
        ('Customer Feedback', {
            'fields': ('customer_rating', 'customer_feedback')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'completed_at', 'cancelled_at')
        }),
    )
