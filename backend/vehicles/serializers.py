"""
Serializers for VehicleUser API endpoints.
"""
from rest_framework import serializers
from .models import VehicleUser


class VehicleUserSerializer(serializers.ModelSerializer):
    """
    Serializer for VehicleUser model.
    Handles serialization/deserialization with validation.
    """
    
    class Meta:
        model = VehicleUser
        fields = ['id', 'name', 'email', 'mobile_number', 'vehicle_number', 'created_at']
        read_only_fields = ['id', 'created_at']
    
    def validate_email(self, value):
        """
        Additional email validation.
        """
        value = value.lower().strip()
        return value
    
    def validate_mobile_number(self, value):
        """
        Normalize mobile number during validation.
        """
        import re
        # Remove formatting characters
        cleaned = re.sub(r'[\s\-\(\)\+]', '', value)
        return cleaned
    
    def validate_vehicle_number(self, value):
        """
        Normalize vehicle number during validation.
        """
        import re
        # Remove separators and convert to uppercase
        cleaned = re.sub(r'[\s\-]', '', value.upper())
        return cleaned

