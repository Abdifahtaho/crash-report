from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.http import HttpResponseRedirect
from django.contrib import messages
from .models import (
    CrashReport, Notification, CrashStatistics, InsuranceCompany, 
    UserProfile, AuditLog, FileAttachment, SystemSettings, ReportTemplate
)
from .services import EmailService


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'department', 'badge_number', 'is_active', 'created_at']
    list_filter = ['role', 'department', 'is_active']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'badge_number']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'role', 'department')
        }),
        ('Contact Information', {
            'fields': ('phone', 'profile_picture')
        }),
        ('Status', {
            'fields': ('is_active', 'created_at')
        }),
    )


@admin.register(CrashReport)
class CrashReportAdmin(admin.ModelAdmin):
    list_display = [
        'report_number', 'date', 'location_city', 'status', 'priority', 
        'total_injuries', 'created_by', 'created_at'
    ]
    list_filter = [
        'status', 'priority', 'date', 'location_city', 'created_at',
        'fatal_injuries', 'serious_injuries', 'minor_injuries'
    ]
    search_fields = [
        'report_number', 'location_city', 'location_road', 'officer_name',
        'vehicle_a_driver_name', 'vehicle_b_driver_name'
    ]
    readonly_fields = [
        'id', 'report_number', 'created_at', 'updated_at', 'submitted_at',
        'total_injuries', 'severity_level'
    ]
    date_hierarchy = 'date'
    list_per_page = 25
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('report_number', 'date', 'time', 'status', 'priority')
        }),
        ('Location', {
            'fields': ('location_city', 'location_road', 'location_landmark', 'latitude', 'longitude')
        }),
        ('Environmental Conditions', {
            'fields': ('environmental_conditions', 'weather_conditions', 'road_surface', 'traffic_control', 'lighting_conditions')
        }),
        ('Collision Information', {
            'fields': ('collision_type', 'weather_temperature', 'speed_limit', 'estimated_speed')
        }),
        ('Vehicle A', {
            'fields': ('vehicle_a_type', 'vehicle_a_license_plate', 'vehicle_a_driver_name', 
                      'vehicle_a_driver_gender', 'vehicle_a_seat_belt', 'vehicle_a_insurance', 'vehicle_a_insurance_policy')
        }),
        ('Vehicle B', {
            'fields': ('vehicle_b_type', 'vehicle_b_license_plate', 'vehicle_b_driver_name', 
                      'vehicle_b_driver_age', 'vehicle_b_driver_license', 'vehicle_b_driver_condition',
                      'vehicle_b_insurance', 'vehicle_b_insurance_policy')
        }),
        ('Injuries', {
            'fields': ('fatal_injuries', 'serious_injuries', 'minor_injuries', 'total_occupants')
        }),
        ('Roadway Conditions', {
            'fields': ('roadway_conditions', 'damage_estimate')
        }),
        ('Reporting Officer', {
            'fields': ('officer_name', 'officer_badge_number', 'officer_signature', 'officer_phone', 'officer_email')
        }),
        ('Additional Information', {
            'fields': ('notes', 'diagram', 'photos')
        }),
        ('Review Information', {
            'fields': ('reviewed_by', 'reviewed_at', 'review_notes'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('created_by', 'created_at', 'updated_at', 'submitted_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['approve_reports', 'reject_reports', 'send_notifications', 'export_reports']
    
    def approve_reports(self, request, queryset):
        updated = queryset.update(status='APPROVED')
        self.message_user(request, f'{updated} reports were successfully approved.')
    approve_reports.short_description = "Approve selected reports"
    
    def reject_reports(self, request, queryset):
        updated = queryset.update(status='REJECTED')
        self.message_user(request, f'{updated} reports were successfully rejected.')
    reject_reports.short_description = "Reject selected reports"
    
    def send_notifications(self, request, queryset):
        success_count = 0
        for report in queryset:
            try:
                EmailService.notify_insurance_companies(report)
                EmailService.notify_supervisors(report)
                success_count += 1
            except Exception as e:
                self.message_user(request, f'Failed to send notification for report {report.report_number}: {e}')
        
        if success_count > 0:
            self.message_user(request, f'Successfully sent notifications for {success_count} reports.')
    send_notifications.short_description = "Send notifications for selected reports"
    
    def export_reports(self, request, queryset):
        # Redirect to export view with selected report IDs
        report_ids = ','.join([str(report.id) for report in queryset])
        return HttpResponseRedirect(f'/admin/export-reports/?ids={report_ids}')
    export_reports.short_description = "Export selected reports"


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['notification_type', 'recipient_email', 'crash_report', 'is_sent', 'sent_at', 'retry_count']
    list_filter = ['notification_type', 'is_sent', 'sent_at']
    search_fields = ['recipient_email', 'recipient_name', 'crash_report__report_number']
    readonly_fields = ['sent_at', 'retry_count']
    
    actions = ['resend_notifications', 'reset_retry_count']
    
    def resend_notifications(self, request, queryset):
        for notification in queryset:
            try:
                EmailService.send_notification(notification)
                notification.is_sent = True
                notification.save()
            except Exception as e:
                self.message_user(request, f'Failed to resend notification {notification.id}: {e}')
        self.message_user(request, 'Notifications resend process completed.')
    resend_notifications.short_description = "Resend selected notifications"
    
    def reset_retry_count(self, request, queryset):
        updated = queryset.update(retry_count=0)
        self.message_user(request, f'{updated} notifications had their retry count reset.')
    reset_retry_count.short_description = "Reset retry count for selected notifications"


@admin.register(CrashStatistics)
class CrashStatisticsAdmin(admin.ModelAdmin):
    list_display = ['date', 'total_reports', 'fatal_injuries', 'serious_injuries', 'minor_injuries', 'updated_at']
    list_filter = ['date']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'date'


@admin.register(InsuranceCompany)
class InsuranceCompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact_person', 'email', 'phone', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'contact_person', 'email']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'model_name', 'object_id', 'ip_address', 'timestamp']
    list_filter = ['action', 'model_name', 'timestamp']
    search_fields = ['user__username', 'action', 'model_name', 'object_id']
    readonly_fields = ['id', 'timestamp']
    date_hierarchy = 'timestamp'
    list_per_page = 50
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False


@admin.register(FileAttachment)
class FileAttachmentAdmin(admin.ModelAdmin):
    list_display = ['filename', 'crash_report', 'file_type', 'file_size', 'uploaded_by', 'uploaded_at']
    list_filter = ['file_type', 'uploaded_at', 'is_public']
    search_fields = ['filename', 'crash_report__report_number', 'uploaded_by__username']
    readonly_fields = ['id', 'uploaded_at', 'file_size']
    
    def file_size_display(self, obj):
        if obj.file_size:
            return f"{obj.file_size / 1024:.1f} KB"
        return "N/A"
    file_size_display.short_description = "File Size"


@admin.register(SystemSettings)
class SystemSettingsAdmin(admin.ModelAdmin):
    list_display = ['key', 'is_public', 'created_at', 'updated_at']
    list_filter = ['is_public', 'created_at']
    search_fields = ['key', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    def has_delete_permission(self, request, obj=None):
        # Prevent deletion of critical system settings
        return False


@admin.register(ReportTemplate)
class ReportTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'created_by', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']


# Custom admin site configuration
admin.site.site_header = "Crash Report System Administration"
admin.site.site_title = "Crash Report Admin"
admin.site.index_title = "Welcome to Crash Report System Administration" 