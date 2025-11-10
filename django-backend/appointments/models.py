"""Models for appointments app - Customers and Appointments."""

from django.db import models
from django.utils import timezone
from accounts.models import Company, Individual, TeamMember
import random
import string


class Customer(models.Model):
    """Customer information."""

    customer_id = models.AutoField(primary_key=True)
    full_name = models.CharField(max_length=255)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20)
    address = models.TextField()
    city = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=50, blank=True, null=True)
    zip_code = models.CharField(max_length=20, blank=True, null=True)
    country = models.CharField(max_length=50, default='USA')
    preferences = models.JSONField(blank=True, null=True)
    communication_preferences = models.JSONField(
        blank=True,
        null=True,
        help_text='{"email": true, "sms": true, "call": true}'
    )
    loyalty_status = models.CharField(max_length=20, default='new')
    lifetime_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    last_contact = models.DateTimeField(blank=True, null=True)
    deleted_at = models.DateTimeField(blank=True, null=True)
    gdpr_consent = models.BooleanField(default=False)
    gdpr_consent_date = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'customers'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.full_name} ({self.phone})"

    def soft_delete(self):
        """Soft delete for GDPR compliance."""
        self.deleted_at = timezone.now()
        self.save()


class Appointment(models.Model):
    """Service appointment."""

    JOB_TYPE_CHOICES = [
        ('emergency', 'Emergency'),
        ('repairing', 'Repairing'),
        ('standard', 'Standard'),
        ('installation', 'Installation'),
        ('maintenance', 'Maintenance'),
    ]

    URGENCY_CHOICES = [
        ('emergency', 'Emergency'),
        ('urgent', 'Urgent'),
        ('standard', 'Standard'),
    ]

    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('confirmed', 'Confirmed'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
        ('no_show', 'No Show'),
    ]

    appointment_id = models.AutoField(primary_key=True)
    confirmation_number = models.CharField(max_length=50, unique=True)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.CASCADE,
        related_name='appointments'
    )
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='appointments',
        blank=True,
        null=True
    )
    individual = models.ForeignKey(
        Individual,
        on_delete=models.CASCADE,
        related_name='appointments',
        blank=True,
        null=True
    )
    assigned_technician = models.ForeignKey(
        TeamMember,
        on_delete=models.SET_NULL,
        related_name='appointments',
        blank=True,
        null=True
    )
    service_type = models.CharField(max_length=50)
    job_type = models.CharField(
        max_length=20,
        choices=JOB_TYPE_CHOICES,
        default='standard'
    )
    urgency_level = models.CharField(
        max_length=20,
        choices=URGENCY_CHOICES,
        default='standard'
    )
    scheduled_datetime = models.DateTimeField()
    estimated_duration = models.IntegerField(default=60, help_text='Duration in minutes')
    actual_duration = models.IntegerField(blank=True, null=True, help_text='Duration in minutes')
    service_address = models.TextField()
    job_description = models.TextField(blank=True, null=True)
    special_instructions = models.TextField(blank=True, null=True)
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    actual_cost = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='scheduled'
    )
    cancellation_reason = models.TextField(blank=True, null=True)
    completion_notes = models.TextField(blank=True, null=True)
    customer_rating = models.IntegerField(blank=True, null=True)
    customer_feedback = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    cancelled_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'appointments'
        ordering = ['-scheduled_datetime']

    def __str__(self):
        return f"{self.confirmation_number} - {self.customer.full_name}"

    def save(self, *args, **kwargs):
        """Generate confirmation number if not exists."""
        if not self.confirmation_number:
            self.confirmation_number = self.generate_confirmation_number()
        super().save(*args, **kwargs)

    @staticmethod
    def generate_confirmation_number():
        """Generate unique confirmation number."""
        while True:
            number = 'BW' + ''.join(random.choices(string.digits, k=9))
            if not Appointment.objects.filter(confirmation_number=number).exists():
                return number

    def clean(self):
        """Validate appointment belongs to either company or individual."""
        from django.core.exceptions import ValidationError
        if self.company and self.individual:
            raise ValidationError(
                "Appointment can belong to either company or individual, not both"
            )
        if not self.company and not self.individual:
            raise ValidationError(
                "Appointment must belong to either company or individual"
            )
