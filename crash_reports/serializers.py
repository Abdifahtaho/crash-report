from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    CrashReport, Notification, CrashStatistics, InsuranceCompany, 
    UserProfile, AuditLog, FileAttachment, SystemSettings, ReportTemplate
)
from django.utils import timezone
import json


class JSONListField(serializers.Field):
    """Custom field to handle JSON list fields from form data"""
    
    def to_internal_value(self, data):
        if isinstance(data, str):
            try:
                return json.loads(data)
            except json.JSONDecodeError:
                return []
        elif isinstance(data, list):
            return data
        else:
            return []
    
    def to_representation(self, value):
        return value


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'is_active']
        read_only_fields = ['id', 'is_active']


class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = UserProfile
        fields = '__all__'
        read_only_fields = ['created_at']


class FileAttachmentSerializer(serializers.ModelSerializer):
    uploaded_by = UserSerializer(read_only=True)
    
    class Meta:
        model = FileAttachment
        fields = '__all__'
        read_only_fields = ['id', 'uploaded_at', 'file_size']


class CrashReportSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    reviewed_by = UserSerializer(read_only=True)
    attachments = FileAttachmentSerializer(many=True, read_only=True)
    
    # Use custom fields for JSON list fields
    environmental_conditions = JSONListField()
    collision_type = JSONListField()
    roadway_conditions = JSONListField()
    
    class Meta:
        model = CrashReport
        fields = '__all__'
        read_only_fields = ['id', 'report_number', 'created_at', 'updated_at', 'submitted_at']
    
    def validate_environmental_conditions(self, value):
        """Validate environmental conditions"""
        valid_conditions = ['CLEAR', 'RAIN', 'WIND', 'FOG', 'LIGHTNING', 'DAY', 'DARK', 'OTHER']
        for condition in value:
            if condition not in valid_conditions:
                raise serializers.ValidationError(f"Invalid environmental condition: {condition}")
        return value
    
    def validate_collision_type(self, value):
        """Validate collision types"""
        valid_types = ['VEHICLE_COLLISION', 'VEHICLE_PEDESTRIAN', 'VEHICLE_BICYCLE', 'VEHICLE_ANIMAL', 'OTHER']
        for collision_type in value:
            if collision_type not in valid_types:
                raise serializers.ValidationError(f"Invalid collision type: {collision_type}")
        return value
    
    def validate_roadway_conditions(self, value):
        """Validate roadway conditions"""
        valid_conditions = ['DAMAGED_ROADWAY', 'NO_ROAD_SIGNS', 'NO_STREET_LIGHTS', 'WATER_ON_ROAD', 'POOR_MAINTENANCE']
        for condition in value:
            if condition not in valid_conditions:
                raise serializers.ValidationError(f"Invalid roadway condition: {condition}")
        return value
    
    def create(self, validated_data):
        try:
            # Set created_by if user is authenticated
            request = self.context.get('request')
            if request and request.user.is_authenticated:
                validated_data['created_by'] = request.user
            return super().create(validated_data)
        except Exception as e:
            raise serializers.ValidationError(f"Error creating crash report: {str(e)}")


class CrashReportListSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    severity_level = serializers.ReadOnlyField()
    total_injuries = serializers.ReadOnlyField()
    
    # Use custom fields for JSON list fields
    environmental_conditions = JSONListField()
    collision_type = JSONListField()
    deceased_persons = JSONListField(required=False)

    class Meta:
        model = CrashReport
        fields = [
            'id', 'report_number', 'date', 'time', 'location_city', 'location_road', 'location_landmark',
            'status', 'priority', 'fatal_injuries', 'serious_injuries', 'minor_injuries',
            'total_injuries', 'severity_level', 'created_by', 'created_at', 'updated_at',
            'vehicle_a_type', 'vehicle_a_license_plate', 'vehicle_a_driver_name', 'vehicle_a_driver_gender',
            'vehicle_b_type', 'vehicle_b_license_plate', 'vehicle_b_driver_name', 'vehicle_b_driver_age',
            'officer_name', 'officer_badge_number',
            'environmental_conditions', 'collision_type', 'deceased_persons'
        ]


class NotificationSerializer(serializers.ModelSerializer):
    crash_report = CrashReportListSerializer(read_only=True)
    
    class Meta:
        model = Notification
        fields = '__all__'
        read_only_fields = ['sent_at']


class StatisticsSerializer(serializers.ModelSerializer):
    class Meta:
        model = CrashStatistics
        fields = '__all__'


class InsuranceCompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = InsuranceCompany
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class AuditLogSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = AuditLog
        fields = '__all__'
        read_only_fields = ['id', 'timestamp']


class SystemSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SystemSettings
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class ReportTemplateSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    
    class Meta:
        model = ReportTemplate
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class CrashReportUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating crash reports with review functionality"""
    review_notes = serializers.CharField(required=False, allow_blank=True)
    
    class Meta:
        model = CrashReport
        fields = [
            'status', 'priority', 'review_notes', 'notes', 'weather_conditions',
            'road_surface', 'traffic_control', 'lighting_conditions'
        ]
    
    def update(self, instance, validated_data):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            if 'status' in validated_data and validated_data['status'] != instance.status:
                validated_data['reviewed_by'] = request.user
                validated_data['reviewed_at'] = timezone.now()
        
        return super().update(instance, validated_data)


class BulkActionSerializer(serializers.Serializer):
    """Serializer for bulk actions on crash reports"""
    action = serializers.ChoiceField(choices=[
        ('approve', 'Approve'),
        ('reject', 'Reject'),
        ('delete', 'Delete'),
        ('export', 'Export'),
        ('notify', 'Send Notifications')
    ])
    report_ids = serializers.ListField(
        child=serializers.UUIDField(),
        min_length=1
    )
    additional_data = serializers.JSONField(required=False, default=dict)


class SearchFilterSerializer(serializers.Serializer):
    """Serializer for advanced search and filtering"""
    query = serializers.CharField(required=False, allow_blank=True)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
    location = serializers.CharField(required=False, allow_blank=True)
    status = serializers.ChoiceField(
        choices=CrashReport._meta.get_field('status').choices,
        required=False
    )
    priority = serializers.ChoiceField(
        choices=CrashReport._meta.get_field('priority').choices,
        required=False
    )
    injury_severity = serializers.ChoiceField(
        choices=[('FATAL', 'Fatal'), ('SERIOUS', 'Serious'), ('MINOR', 'Minor'), ('NO_INJURY', 'No Injury')],
        required=False
    )
    officer_name = serializers.CharField(required=False, allow_blank=True)
    page = serializers.IntegerField(min_value=1, required=False, default=1)
    page_size = serializers.IntegerField(min_value=1, max_value=100, required=False, default=20)
    ordering = serializers.CharField(required=False, allow_blank=True) 