"""Admin configuration for accounts app."""

from django.contrib import admin
from .models import Company, Individual, TeamMember, PhoneNumber, PasswordResetToken


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    """Admin interface for Company model."""

    list_display = ['company_id', 'company_name', 'email', 'city', 'state', 'is_verified', 'status', 'created_at']
    list_filter = ['is_verified', 'status', 'subscription_plan', 'created_at']
    search_fields = ['company_name', 'email', 'city', 'state', 'registration_number']
    readonly_fields = ['company_id', 'password_hash', 'created_at', 'updated_at', 'verification_token', 'verification_token_expires']
    fieldsets = (
        ('Basic Information', {
            'fields': ('company_id', 'company_name', 'registration_number', 'email')
        }),
        ('Address', {
            'fields': ('address', 'city', 'state', 'zip_code', 'country')
        }),
        ('Service Information', {
            'fields': ('service_areas', 'business_hours', 'timezone', 'emergency_services_available')
        }),
        ('Pricing & Subscription', {
            'fields': ('base_service_rate', 'warranty_period', 'subscription_plan')
        }),
        ('Account Status', {
            'fields': ('is_verified', 'status', 'verification_token', 'verification_token_expires')
        }),
        ('Security', {
            'fields': ('password_hash',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'deleted_at')
        }),
    )


@admin.register(Individual)
class IndividualAdmin(admin.ModelAdmin):
    """Admin interface for Individual model."""

    list_display = ['individual_id', 'full_name', 'business_name', 'email', 'city', 'state', 'is_verified', 'status', 'created_at']
    list_filter = ['is_verified', 'status', 'emergency_available', 'created_at']
    search_fields = ['full_name', 'business_name', 'email', 'city', 'state', 'license_number']
    readonly_fields = ['individual_id', 'password_hash', 'created_at', 'updated_at', 'verification_token', 'verification_token_expires']
    fieldsets = (
        ('Basic Information', {
            'fields': ('individual_id', 'full_name', 'business_name', 'license_number', 'email', 'phone')
        }),
        ('Address', {
            'fields': ('service_address', 'city', 'state', 'zip_code', 'country')
        }),
        ('Service Information', {
            'fields': ('service_areas', 'working_hours', 'timezone', 'specializations', 'emergency_available')
        }),
        ('Experience & Credentials', {
            'fields': ('years_of_experience', 'certifications', 'insurance_info')
        }),
        ('Pricing', {
            'fields': ('base_rate', 'hourly_rate', 'warranty_period')
        }),
        ('Account Status', {
            'fields': ('is_verified', 'status', 'verification_token', 'verification_token_expires')
        }),
        ('Security', {
            'fields': ('password_hash',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'deleted_at')
        }),
    )


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    """Admin interface for TeamMember model."""

    list_display = ['member_id', 'full_name', 'company', 'email', 'role', 'is_active', 'hire_date', 'created_at']
    list_filter = ['role', 'is_active', 'hire_date', 'created_at']
    search_fields = ['full_name', 'email', 'phone', 'license_number', 'company__company_name']
    readonly_fields = ['member_id', 'created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('member_id', 'company', 'full_name', 'email', 'phone')
        }),
        ('Role & Status', {
            'fields': ('role', 'is_active', 'hire_date')
        }),
        ('Skills & Credentials', {
            'fields': ('skills', 'certifications', 'license_number')
        }),
        ('Availability', {
            'fields': ('availability_schedule',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(PhoneNumber)
class PhoneNumberAdmin(admin.ModelAdmin):
    """Admin interface for PhoneNumber model."""

    list_display = ['phone_id', 'phone_number', 'phone_type', 'company', 'individual', 'is_active', 'created_at']
    list_filter = ['phone_type', 'is_active', 'created_at']
    search_fields = ['phone_number', 'twilio_sid', 'company__company_name', 'individual__full_name']
    readonly_fields = ['phone_id', 'created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('phone_id', 'phone_number', 'phone_type')
        }),
        ('Owner', {
            'fields': ('company', 'individual')
        }),
        ('Twilio Information', {
            'fields': ('twilio_sid', 'sip_trunk_sid')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(PasswordResetToken)
class PasswordResetTokenAdmin(admin.ModelAdmin):
    """Admin interface for PasswordResetToken model."""

    list_display = ['token_id', 'email', 'user_type', 'expires_at', 'used', 'created_at']
    list_filter = ['user_type', 'used', 'expires_at', 'created_at']
    search_fields = ['token', 'email']
    readonly_fields = ['token_id', 'token', 'created_at']
    fieldsets = (
        ('Token Information', {
            'fields': ('token_id', 'token')
        }),
        ('User Information', {
            'fields': ('email', 'user_type')
        }),
        ('Status', {
            'fields': ('expires_at', 'used')
        }),
        ('Timestamps', {
            'fields': ('created_at',)
        }),
    )
