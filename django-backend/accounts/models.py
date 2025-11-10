"""Models for accounts app - Companies, Individuals, Team Members, Phone Numbers."""

from django.db import models
from django.contrib.postgres.fields import ArrayField
from django.core.validators import EmailValidator, MinLengthValidator
from django.utils import timezone as django_timezone
import secrets


class Company(models.Model):
    """Plumbing company account."""

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('suspended', 'Suspended'),
    ]

    SUBSCRIPTION_CHOICES = [
        ('basic', 'Basic'),
        ('professional', 'Professional'),
        ('enterprise', 'Enterprise'),
    ]

    company_id = models.AutoField(primary_key=True)
    company_name = models.CharField(max_length=255)
    registration_number = models.CharField(max_length=100, blank=True, null=True)
    address = models.TextField()
    city = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=50, blank=True, null=True)
    zip_code = models.CharField(max_length=20, blank=True, null=True)
    country = models.CharField(max_length=50, default='USA')
    service_areas = ArrayField(
        models.CharField(max_length=100),
        blank=True,
        default=list,
        help_text="Array of service area names"
    )
    business_hours = models.JSONField(
        blank=True,
        null=True,
        help_text='{"monday": "9:00-17:00", "tuesday": "9:00-17:00", ...}'
    )
    timezone = models.CharField(max_length=50, default='America/New_York')
    emergency_services_available = models.BooleanField(default=False)
    base_service_rate = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    warranty_period = models.CharField(max_length=50, blank=True, null=True)
    email = models.EmailField(unique=True, validators=[EmailValidator()])
    password_hash = models.CharField(max_length=255)
    is_verified = models.BooleanField(default=False)
    verification_token = models.CharField(max_length=255, blank=True, null=True)
    verification_token_expires = models.DateTimeField(blank=True, null=True)
    subscription_plan = models.CharField(
        max_length=50,
        choices=SUBSCRIPTION_CHOICES,
        default='basic'
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active'
    )
    created_at = models.DateTimeField(default=django_timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'companies'
        verbose_name_plural = 'Companies'
        ordering = ['-created_at']

    def __str__(self):
        return self.company_name

    def generate_verification_token(self):
        """Generate a secure verification token."""
        self.verification_token = secrets.token_urlsafe(32)
        self.verification_token_expires = django_timezone.now() + django_timezone.timedelta(hours=24)
        return self.verification_token

    def soft_delete(self):
        """Soft delete for GDPR compliance."""
        self.deleted_at = django_timezone.now()
        self.status = 'inactive'
        self.save()


class Individual(models.Model):
    """Individual plumber account."""

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('suspended', 'Suspended'),
    ]

    individual_id = models.AutoField(primary_key=True)
    full_name = models.CharField(max_length=255)
    business_name = models.CharField(max_length=255, blank=True, null=True)
    license_number = models.CharField(max_length=100, blank=True, null=True)
    years_of_experience = models.IntegerField(blank=True, null=True)
    service_address = models.TextField()
    city = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=50, blank=True, null=True)
    zip_code = models.CharField(max_length=20, blank=True, null=True)
    country = models.CharField(max_length=50, default='USA')
    service_areas = ArrayField(
        models.CharField(max_length=100),
        blank=True,
        default=list
    )
    working_hours = models.JSONField(blank=True, null=True)
    timezone = models.CharField(max_length=50, default='America/New_York')
    specializations = ArrayField(
        models.CharField(max_length=100),
        blank=True,
        default=list
    )
    emergency_available = models.BooleanField(default=False)
    base_rate = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    warranty_period = models.CharField(max_length=50, blank=True, null=True)
    email = models.EmailField(unique=True, validators=[EmailValidator()])
    password_hash = models.CharField(max_length=255)
    phone = models.CharField(max_length=20, blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    verification_token = models.CharField(max_length=255, blank=True, null=True)
    verification_token_expires = models.DateTimeField(blank=True, null=True)
    insurance_info = models.TextField(blank=True, null=True)
    certifications = ArrayField(
        models.CharField(max_length=200),
        blank=True,
        default=list
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active'
    )
    created_at = models.DateTimeField(default=django_timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'individuals'
        ordering = ['-created_at']

    def __str__(self):
        return self.business_name or self.full_name

    def generate_verification_token(self):
        """Generate a secure verification token."""
        self.verification_token = secrets.token_urlsafe(32)
        self.verification_token_expires = django_timezone.now() + django_timezone.timedelta(hours=24)
        return self.verification_token

    def soft_delete(self):
        """Soft delete for GDPR compliance."""
        self.deleted_at = django_timezone.now()
        self.status = 'inactive'
        self.save()


class TeamMember(models.Model):
    """Team member working for a company."""

    member_id = models.AutoField(primary_key=True)
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='team_members'
    )
    full_name = models.CharField(max_length=255)
    email = models.EmailField(validators=[EmailValidator()])
    phone = models.CharField(max_length=20)
    role = models.CharField(max_length=50, default='technician')
    skills = ArrayField(
        models.CharField(max_length=100),
        blank=True,
        default=list
    )
    certifications = ArrayField(
        models.CharField(max_length=200),
        blank=True,
        default=list
    )
    license_number = models.CharField(max_length=100, blank=True, null=True)
    hire_date = models.DateField(blank=True, null=True)
    availability_schedule = models.JSONField(
        blank=True,
        null=True,
        help_text='Weekly availability schedule'
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=django_timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'team_members'
        ordering = ['full_name']

    def __str__(self):
        return f"{self.full_name} - {self.company.company_name}"


class PhoneNumber(models.Model):
    """Phone numbers associated with companies or individuals."""

    PHONE_TYPE_CHOICES = [
        ('main', 'Main'),
        ('forwarded', 'Forwarded'),
        ('emergency', 'Emergency'),
    ]

    phone_id = models.AutoField(primary_key=True)
    phone_number = models.CharField(max_length=20, unique=True)
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='phone_numbers',
        blank=True,
        null=True
    )
    individual = models.ForeignKey(
        Individual,
        on_delete=models.CASCADE,
        related_name='phone_numbers',
        blank=True,
        null=True
    )
    phone_type = models.CharField(
        max_length=20,
        choices=PHONE_TYPE_CHOICES,
        default='main'
    )
    twilio_sid = models.CharField(max_length=100, blank=True, null=True)
    sip_trunk_sid = models.CharField(max_length=100, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=django_timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'phone_numbers'
        ordering = ['-created_at']

    def __str__(self):
        owner = self.company or self.individual
        return f"{self.phone_number} ({owner})"

    def clean(self):
        """Validate that phone belongs to either company or individual, not both."""
        from django.core.exceptions import ValidationError
        if self.company and self.individual:
            raise ValidationError(
                "Phone number can belong to either company or individual, not both"
            )
        if not self.company and not self.individual:
            raise ValidationError(
                "Phone number must belong to either company or individual"
            )


class PasswordResetToken(models.Model):
    """Password reset tokens for companies and individuals."""

    USER_TYPE_CHOICES = [
        ('company', 'Company'),
        ('individual', 'Individual'),
    ]

    token_id = models.AutoField(primary_key=True)
    email = models.EmailField()
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES)
    token = models.CharField(max_length=255, unique=True)
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=django_timezone.now)

    class Meta:
        db_table = 'password_reset_tokens'
        ordering = ['-created_at']

    def __str__(self):
        return f"Reset token for {self.email}"

    @classmethod
    def create_token(cls, email, user_type):
        """Create a new password reset token."""
        token = secrets.token_urlsafe(32)
        expires_at = django_timezone.now() + django_timezone.timedelta(hours=1)
        return cls.objects.create(
            email=email,
            user_type=user_type,
            token=token,
            expires_at=expires_at
        )

    def is_valid(self):
        """Check if token is still valid."""
        return not self.used and django_timezone.now() < self.expires_at
