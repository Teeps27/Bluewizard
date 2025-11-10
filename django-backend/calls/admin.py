"""Admin configuration for calls app."""

from django.contrib import admin
from .models import CallLog, AuditLog


@admin.register(CallLog)
class CallLogAdmin(admin.ModelAdmin):
    """Admin interface for CallLog model."""

    list_display = ['call_id', 'call_sid', 'customer', 'company', 'individual', 'caller_number', 'called_number', 'call_datetime', 'duration', 'outcome']
    list_filter = ['outcome', 'customer_sentiment', 'follow_up_required', 'call_datetime', 'created_at']
    search_fields = ['call_sid', 'customer__full_name', 'customer__phone', 'caller_number', 'called_number', 'company__company_name', 'individual__full_name']
    readonly_fields = ['call_id', 'created_at', 'updated_at']
    date_hierarchy = 'call_datetime'
    fieldsets = (
        ('Basic Information', {
            'fields': ('call_id', 'call_sid', 'livekit_room_name', 'customer')
        }),
        ('Service Provider', {
            'fields': ('company', 'individual')
        }),
        ('Call Details', {
            'fields': ('caller_number', 'called_number', 'call_datetime', 'duration')
        }),
        ('Appointment Reference', {
            'fields': ('appointment',)
        }),
        ('Call Recording & Transcript', {
            'fields': ('call_recording_url', 'transcript', 'ai_summary')
        }),
        ('Call Outcome', {
            'fields': ('outcome', 'customer_sentiment', 'agent_performance_score')
        }),
        ('Follow-up', {
            'fields': ('follow_up_required', 'follow_up_notes')
        }),
        ('Metadata', {
            'fields': ('call_metadata',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'deleted_at')
        }),
    )

    def get_queryset(self, request):
        """Override to show deleted call logs in admin."""
        # Show all call logs including soft-deleted ones
        return CallLog.objects.all()


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """Admin interface for AuditLog model (read-only)."""

    list_display = ['log_id', 'user_type', 'user_id', 'action', 'entity_type', 'entity_id', 'ip_address', 'created_at']
    list_filter = ['user_type', 'action', 'entity_type', 'created_at']
    search_fields = ['user_type', 'user_id', 'action', 'entity_type', 'entity_id', 'ip_address']
    readonly_fields = ['log_id', 'user_type', 'user_id', 'action', 'entity_type', 'entity_id', 'old_values', 'new_values', 'ip_address', 'user_agent', 'created_at']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('Audit Information', {
            'fields': ('log_id', 'user_type', 'user_id', 'action', 'entity_type', 'entity_id')
        }),
        ('Changes', {
            'fields': ('old_values', 'new_values')
        }),
        ('Request Information', {
            'fields': ('ip_address', 'user_agent')
        }),
        ('Timestamp', {
            'fields': ('created_at',)
        }),
    )

    def has_add_permission(self, request):
        """Prevent manual creation of audit logs."""
        return False

    def has_delete_permission(self, request, obj=None):
        """Prevent deletion of audit logs."""
        return False
