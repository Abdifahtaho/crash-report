from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid
from datetime import datetime


class UserProfile(models.Model):
    """Extended user profile for role-based access"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=[
        ('POLICE_OFFICER', 'Police Officer'),
        ('INSURANCE_AGENT', 'Insurance Agent'),
        ('ADMIN', 'Administrator'),
        ('SUPERVISOR', 'Supervisor')
    ])
    badge_number = models.CharField(max_length=20, blank=True)
    department = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(null=True, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.role}"


class AuditLog(models.Model):
    """Audit trail for all system actions"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=100)
    model_name = models.CharField(max_length=100)
    object_id = models.CharField(max_length=100)
    old_values = models.JSONField(default=dict, blank=True)
    new_values = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', 'action', 'timestamp']),
            models.Index(fields=['model_name', 'object_id']),
        ]
    
    def __str__(self):
        return f"{self.user} - {self.action} - {self.timestamp}"


class FileAttachment(models.Model):
    """File attachments for crash reports"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    crash_report = models.ForeignKey('CrashReport', on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='attachments/')
    filename = models.CharField(max_length=255)
    file_type = models.CharField(max_length=100)
    file_size = models.BigIntegerField()
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True)
    is_public = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.filename} - {self.crash_report.report_number}"


class CrashReport(models.Model):
    # Basic Information
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    report_number = models.CharField(max_length=20, unique=True, blank=True)
    date = models.DateField()
    time = models.TimeField(null=True, blank=True)
    location_city = models.CharField(max_length=100)
    location_road = models.CharField(max_length=200)
    location_landmark = models.CharField(max_length=200, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    
    # Environmental Conditions (JSON field for multiple selections)
    environmental_conditions = models.JSONField(default=list)
    
    # Collision Type (JSON field for multiple selections)
    collision_type = models.JSONField(default=list)
    
    # Vehicle Information
    vehicle_a_type = models.CharField(max_length=100)
    vehicle_a_license_plate = models.CharField(max_length=20)
    vehicle_a_driver_name = models.CharField(max_length=100)
    vehicle_a_driver_gender = models.CharField(max_length=10, choices=[('MALE', 'Male'), ('FEMALE', 'Female')])
    vehicle_a_seat_belt = models.CharField(max_length=5, choices=[('YES', 'Yes'), ('NO', 'No')])
    vehicle_a_insurance = models.CharField(max_length=100, blank=True)
    vehicle_a_insurance_policy = models.CharField(max_length=50, blank=True)
    
    vehicle_b_type = models.CharField(max_length=100)
    vehicle_b_license_plate = models.CharField(max_length=20)
    vehicle_b_driver_name = models.CharField(max_length=100)
    vehicle_b_driver_age = models.IntegerField(validators=[MinValueValidator(16), MaxValueValidator(120)])
    vehicle_b_driver_license = models.CharField(max_length=5, choices=[('YES', 'Yes'), ('NO', 'No')])
    vehicle_b_driver_condition = models.CharField(max_length=20, choices=[
        ('NORMAL', 'Normal'),
        ('ALCOHOL', 'Alcohol'),
        ('DRUGS', 'Drugs')
    ])
    vehicle_b_insurance = models.CharField(max_length=100, blank=True)
    vehicle_b_insurance_policy = models.CharField(max_length=50, blank=True)
    
    # Injured Persons
    fatal_injuries = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    serious_injuries = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    minor_injuries = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    total_occupants = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    deceased_persons = models.JSONField(default=list, blank=True)
    
    # Roadway Conditions (JSON field for multiple selections)
    roadway_conditions = models.JSONField(default=list)
    
    # Reporting Officer
    officer_name = models.CharField(max_length=100)
    officer_badge_number = models.CharField(max_length=20)
    officer_signature = models.TextField(blank=True)  # Could be base64 encoded signature
    officer_phone = models.CharField(max_length=20, blank=True)
    officer_email = models.EmailField(blank=True)
    
    # Additional Information
    weather_temperature = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    speed_limit = models.IntegerField(null=True, blank=True)
    estimated_speed = models.IntegerField(null=True, blank=True)
    damage_estimate = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True)
    
    # Media
    diagram = models.ImageField(upload_to='diagrams/', blank=True, null=True)
    photos = models.JSONField(default=list)  # List of photo file paths
    
    # Status and Workflow
    status = models.CharField(max_length=20, choices=[
        ('DRAFT', 'Draft'),
        ('SUBMITTED', 'Submitted'),
        ('UNDER_REVIEW', 'Under Review'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ], default='DRAFT')
    
    priority = models.CharField(max_length=20, choices=[
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('URGENT', 'Urgent')
    ], default='MEDIUM')
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_reports')
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_notes = models.TextField(blank=True)
    
    # Enhanced fields
    weather_conditions = models.CharField(max_length=100, blank=True)
    road_surface = models.CharField(max_length=50, blank=True)
    traffic_control = models.CharField(max_length=100, blank=True)
    lighting_conditions = models.CharField(max_length=50, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['date', 'status']),
            models.Index(fields=['location_city', 'location_road']),
            models.Index(fields=['created_by', 'status']),
            models.Index(fields=['priority', 'status']),
        ]

    def __str__(self):
        return f"{self.report_number} - {self.date} - {self.location_city}"

    def save(self, *args, **kwargs):
        if not self.report_number:
            # Generate report number: CR-YYYYMMDD-XXXX
            today = datetime.now().date()
            date_str = today.strftime('%Y%m%d')
            
            # Get count of reports for today
            today_reports = CrashReport.objects.filter(date=today).count()
            self.report_number = f"CR-{date_str}-{today_reports + 1:04d}"
        
        if self.status == 'SUBMITTED' and not self.submitted_at:
            self.submitted_at = datetime.now()
        
        super().save(*args, **kwargs)

    @property
    def total_injuries(self):
        return self.fatal_injuries + self.serious_injuries + self.minor_injuries

    @property
    def severity_level(self):
        if self.fatal_injuries > 0:
            return 'FATAL'
        elif self.serious_injuries > 0:
            return 'SERIOUS'
        elif self.minor_injuries > 0:
            return 'MINOR'
        else:
            return 'NO_INJURY'


class Notification(models.Model):
    """Email notifications system"""
    crash_report = models.ForeignKey(CrashReport, on_delete=models.CASCADE)
    recipient_email = models.EmailField()
    recipient_name = models.CharField(max_length=100)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=25, choices=[
        ('REPORT_SUBMITTED', 'Report Submitted'),
        ('REPORT_UPDATED', 'Report Updated'),
        ('INSURANCE_NOTIFICATION', 'Insurance Notification'),
        ('SUPERVISOR_ALERT', 'Supervisor Alert'),
        ('REMINDER', 'Reminder')
    ])
    sent_at = models.DateTimeField(auto_now_add=True)
    is_sent = models.BooleanField(default=False)
    error_message = models.TextField(blank=True)
    retry_count = models.IntegerField(default=0)
    max_retries = models.IntegerField(default=3)
    
    class Meta:
        ordering = ['-sent_at']
        indexes = [
            models.Index(fields=['notification_type', 'is_sent']),
            models.Index(fields=['recipient_email', 'sent_at']),
        ]

    def __str__(self):
        return f"{self.notification_type} to {self.recipient_email}"


class CrashStatistics(models.Model):
    """Cached statistics for dashboard"""
    date = models.DateField(unique=True)
    total_reports = models.IntegerField(default=0)
    fatal_injuries = models.IntegerField(default=0)
    serious_injuries = models.IntegerField(default=0)
    minor_injuries = models.IntegerField(default=0)
    vehicle_collisions = models.IntegerField(default=0)
    pedestrian_collisions = models.IntegerField(default=0)
    bicycle_collisions = models.IntegerField(default=0)
    animal_collisions = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date']
        verbose_name_plural = 'Crash Statistics'

    def __str__(self):
        return f"Statistics for {self.date}"


class InsuranceCompany(models.Model):
    """Insurance company information for notifications"""
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    contact_person = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Enhanced fields
    address = models.TextField(blank=True)
    website = models.URLField(blank=True)
    notification_preferences = models.JSONField(default=dict)
    
    def __str__(self):
        return self.name


class SystemSettings(models.Model):
    """System-wide configuration settings"""
    key = models.CharField(max_length=100, unique=True)
    value = models.JSONField()
    description = models.TextField(blank=True)
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = 'System Settings'
    
    def __str__(self):
        return self.key


class ReportTemplate(models.Model):
    """Customizable report templates"""
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    template_data = models.JSONField()
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name