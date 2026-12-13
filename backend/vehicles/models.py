"""
VehicleUser model for storing vehicle user information.
"""
import re
from django.db import models
from django.core.validators import EmailValidator, ValidationError
from django.utils import timezone


def validate_mobile_number(value):
    """
    Validate mobile number format.
    Accepts formats like: +1234567890, 1234567890, (123) 456-7890, etc.
    """
    # Remove common formatting characters
    cleaned = re.sub(r'[\s\-\(\)\+]', '', value)
    
    # Check if it's all digits and has reasonable length (7-15 digits)
    if not cleaned.isdigit():
        raise ValidationError('Mobile number must contain only digits and valid formatting characters.')
    
    if len(cleaned) < 7 or len(cleaned) > 15:
        raise ValidationError('Mobile number must be between 7 and 15 digits.')


def validate_vehicle_number(value):
    """
    Validate vehicle number format.
    Accepts formats like: ABC1234, AB-12-CD-3456, etc.
    """
    # Remove common separators
    cleaned = re.sub(r'[\s\-]', '', value.upper())
    
    # Basic validation: should contain alphanumeric characters
    if not re.match(r'^[A-Z0-9]{4,15}$', cleaned):
        raise ValidationError(
            'Vehicle number must be alphanumeric and between 4-15 characters. '
            'Format examples: ABC1234, AB12CD3456'
        )


class VehicleUser(models.Model):
    """
    Model to store vehicle user information.
    
    Fields:
        name: User's full name
        email: Unique email address (validated)
        mobile_number: Mobile phone number (validated format)
        vehicle_number: Unique vehicle registration number (validated format)
        created_at: Timestamp of record creation
    """
    name = models.CharField(
        max_length=255,
        help_text="Full name of the vehicle user"
    )
    
    email = models.EmailField(
        unique=True,
        validators=[EmailValidator()],
        help_text="Unique email address"
    )
    
    mobile_number = models.CharField(
        max_length=20,
        validators=[validate_mobile_number],
        help_text="Mobile phone number (7-15 digits)"
    )
    
    vehicle_number = models.CharField(
        max_length=20,
        unique=True,
        validators=[validate_vehicle_number],
        help_text="Vehicle registration number (alphanumeric, 4-15 chars)"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the record was created"
    )
    
    class Meta:
        db_table = 'vehicle_users'
        verbose_name = 'Vehicle User'
        verbose_name_plural = 'Vehicle Users'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['mobile_number']),
            models.Index(fields=['vehicle_number']),
            models.Index(fields=['name']),
        ]
    
    def __str__(self):
        return f"{self.name} - {self.vehicle_number}"
    
    def clean(self):
        """
        Additional model-level validation.
        """
        super().clean()
        
        # Normalize mobile number (remove formatting)
        if self.mobile_number:
            self.mobile_number = re.sub(r'[\s\-\(\)\+]', '', self.mobile_number)
        
        # Normalize vehicle number (uppercase, remove separators)
        if self.vehicle_number:
            self.vehicle_number = re.sub(r'[\s\-]', '', self.vehicle_number.upper())
    
    def save(self, *args, **kwargs):
        """
        Override save to ensure clean() is called.
        """
        self.full_clean()
        super().save(*args, **kwargs)
