"""Models for calls app - Call Logs and Audit Logs."""

from django.db import models
from django.utils import timezone
from accounts.models import Company, Individual
from appointments.models import Customer, Appointment


class CallLog(models.Model):
    """Log of all calls handled by the AI agent."""

    call_id = models.AutoField(primary_key=True)
    call_sid = models.CharField(max_length=100, blank=True, null=True, help_text='Twilio Call SID')
    livekit_room_name = models.CharField(max_length=255, blank=True, null=True)
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='call_logs',
        blank=True,
        null=True
    )
    individual = models.ForeignKey(
        Individual,
        on_delete=models.CASCADE,
        related_name='call_logs',
        blank=True,
        null=True
    )
    customer = models.ForeignKey(
        Customer,
        on_delete=models.SET_NULL,
        related_name='call_logs',
        blank=True,
        null=True
    )
    appointment = models.ForeignKey(
        Appointment,
        on_delete=models.SET_NULL,
        related_name='call_logs',
        blank=True,
        null=True
    )
    caller_number = models.CharField(max_length=20)
    called_number = models.CharField(max_length=20)
    call_datetime = models.DateTimeField(default=timezone.now)
    duration = models.IntegerField(default=0, help_text='Duration in seconds')
    call_recording_url = models.TextField(blank=True, null=True)
    transcript = models.TextField(blank=True, null=True)
    ai_summary = models.TextField(blank=True, null=True)
    outcome = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text='scheduled, callback, no_service, information_only, etc.'
    )
    customer_sentiment = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        choices=[
            ('positive', 'Positive'),
            ('neutral', 'Neutral'),
            ('negative', 'Negative'),
        ]
    )
    agent_performance_score = models.IntegerField(blank=True, null=True)
    follow_up_required = models.BooleanField(default=False)
    follow_up_notes = models.TextField(blank=True, null=True)
    call_metadata = models.JSONField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'call_logs'
        ordering = ['-call_datetime']
        indexes = [
            models.Index(fields=['call_datetime']),
            models.Index(fields=['outcome']),
            models.Index(fields=['caller_number']),
        ]

    def __str__(self):
        owner = self.company or self.individual
        return f"Call from {self.caller_number} to {owner} at {self.call_datetime}"

    def clean(self):
        """Validate call belongs to either company or individual."""
        from django.core.exceptions import ValidationError
        if self.company and self.individual:
            raise ValidationError(
                "Call can belong to either company or individual, not both"
            )
        if not self.company and not self.individual:
            raise ValidationError(
                "Call must belong to either company or individual"
            )

    def soft_delete(self):
        """Soft delete for GDPR compliance."""
        self.deleted_at = timezone.now()
        self.save()


class AuditLog(models.Model):
    """Audit trail for GDPR compliance and security."""

    USER_TYPE_CHOICES = [
        ('company', 'Company'),
        ('individual', 'Individual'),
        ('customer', 'Customer'),
        ('system', 'System'),
    ]

    log_id = models.AutoField(primary_key=True)
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES, blank=True, null=True)
    user_id = models.IntegerField(blank=True, null=True)
    action = models.CharField(max_length=100)
    entity_type = models.CharField(max_length=50, blank=True, null=True)
    entity_id = models.IntegerField(blank=True, null=True)
    old_values = models.JSONField(blank=True, null=True)
    new_values = models.JSONField(blank=True, null=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'audit_logs'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user_type', 'user_id']),
            models.Index(fields=['entity_type', 'entity_id']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.user_type} {self.user_id} - {self.action} at {self.created_at}"

    @classmethod
    def log_action(cls, user_type, user_id, action, entity_type=None, entity_id=None,
                   old_values=None, new_values=None, ip_address=None, user_agent=None):
        """Create an audit log entry."""
        return cls.objects.create(
            user_type=user_type,
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            old_values=old_values,
            new_values=new_values,
            ip_address=ip_address,
            user_agent=user_agent
        )
