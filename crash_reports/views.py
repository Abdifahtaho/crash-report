from rest_framework import viewsets, status, permissions, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q, Count, Sum
from django.utils import timezone
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from django.contrib.auth.models import User
from datetime import datetime, timedelta
import csv
import json
from .models import (
    CrashReport, Notification, CrashStatistics, InsuranceCompany, 
    UserProfile, AuditLog, FileAttachment, SystemSettings, ReportTemplate
)
from .serializers import (
    CrashReportSerializer, CrashReportListSerializer, NotificationSerializer,
    StatisticsSerializer, InsuranceCompanySerializer, UserProfileSerializer,
    AuditLogSerializer, FileAttachmentSerializer, SystemSettingsSerializer,
    ReportTemplateSerializer, CrashReportUpdateSerializer, BulkActionSerializer,
    SearchFilterSerializer
)
from .services import (
    EmailService, AuditService, StatisticsService, FileService, SearchService
)

import logging
logger = logging.getLogger(__name__)

# Standalone export view
def export_reports_csv(request):
    """Export crash reports to CSV or Excel with improved formatting"""
    format_type = request.GET.get('format', 'csv').lower()
    
    # Get all crash reports
    queryset = CrashReport.objects.all().select_related('created_by').order_by('-created_at')
    
    if format_type == 'excel':
        # Excel export using openpyxl
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment, PatternFill
            from openpyxl.utils import get_column_letter
            
            wb = Workbook()
            ws = wb.active
            ws.title = "Crash Reports"
            
            # Define headers with better organization
            headers = [
                'Report Number', 'Date', 'Time', 'Status', 'Priority',
                'City', 'Road', 'Landmark',
                'Vehicle A Type', 'Vehicle A Plate', 'Driver A Name', 'Driver A Gender',
                'Vehicle B Type', 'Vehicle B Plate', 'Driver B Name', 'Driver B Age',
                'Fatal Injuries', 'Serious Injuries', 'Minor Injuries', 'Total Injuries',
                'Officer Name', 'Badge Number', 'Created At'
            ]
            
            # Style the header row
            header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF")
            
            for col_num, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col_num)
                cell.value = header
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal='center', vertical='center')
            
            # Add data rows
            for row_num, report in enumerate(queryset, 2):
                ws.cell(row=row_num, column=1, value=report.report_number)
                ws.cell(row=row_num, column=2, value=str(report.date))
                ws.cell(row=row_num, column=3, value=str(report.time) if report.time else '')
                ws.cell(row=row_num, column=4, value=report.status)
                ws.cell(row=row_num, column=5, value=report.priority)
                ws.cell(row=row_num, column=6, value=report.location_city)
                ws.cell(row=row_num, column=7, value=report.location_road)
                ws.cell(row=row_num, column=8, value=report.location_landmark or '')
                ws.cell(row=row_num, column=9, value=report.vehicle_a_type or '')
                ws.cell(row=row_num, column=10, value=report.vehicle_a_license_plate or '')
                ws.cell(row=row_num, column=11, value=report.vehicle_a_driver_name or '')
                ws.cell(row=row_num, column=12, value=report.vehicle_a_driver_gender or '')
                ws.cell(row=row_num, column=13, value=report.vehicle_b_type or '')
                ws.cell(row=row_num, column=14, value=report.vehicle_b_license_plate or '')
                ws.cell(row=row_num, column=15, value=report.vehicle_b_driver_name or '')
                ws.cell(row=row_num, column=16, value=str(report.vehicle_b_driver_age) if report.vehicle_b_driver_age else '')
                ws.cell(row=row_num, column=17, value=report.fatal_injuries)
                ws.cell(row=row_num, column=18, value=report.serious_injuries)
                ws.cell(row=row_num, column=19, value=report.minor_injuries)
                ws.cell(row=row_num, column=20, value=report.total_injuries)
                ws.cell(row=row_num, column=21, value=report.officer_name)
                ws.cell(row=row_num, column=22, value=report.officer_badge_number or '')
                ws.cell(row=row_num, column=23, value=str(report.created_at))
            
            # Auto-adjust column widths
            for col_num in range(1, len(headers) + 1):
                column_letter = get_column_letter(col_num)
                ws.column_dimensions[column_letter].width = 15
            
            # Save to response
            from io import BytesIO
            output = BytesIO()
            wb.save(output)
            output.seek(0)
            
            response = HttpResponse(
                output.read(),
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="crash_reports_{datetime.now().strftime("%Y%m%d")}.xlsx"'
            return response
            
        except ImportError:
            # Fallback to CSV if openpyxl is not available
            format_type = 'csv'
    
    # CSV export with improved formatting
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="crash_reports_{datetime.now().strftime("%Y%m%d")}.csv"'
    
    writer = csv.writer(response, delimiter=',', quotechar='"', quoting=csv.QUOTE_MINIMAL)
    
    # Write headers
    writer.writerow([
        'Report Number', 'Date', 'Time', 'Status', 'Priority',
        'City', 'Road', 'Landmark',
        'Vehicle A Type', 'Vehicle A Plate', 'Driver A Name', 'Driver A Gender',
        'Vehicle B Type', 'Vehicle B Plate', 'Driver B Name', 'Driver B Age',
        'Fatal Injuries', 'Serious Injuries', 'Minor Injuries', 'Total Injuries',
        'Officer Name', 'Badge Number', 'Created At'
    ])
    
    # Write data rows
    for report in queryset:
        writer.writerow([
            report.report_number,
            report.date,
            report.time if report.time else '',
            report.status,
            report.priority,
            report.location_city,
            report.location_road,
            report.location_landmark or '',
            report.vehicle_a_type or '',
            report.vehicle_a_license_plate or '',
            report.vehicle_a_driver_name or '',
            report.vehicle_a_driver_gender or '',
            report.vehicle_b_type or '',
            report.vehicle_b_license_plate or '',
            report.vehicle_b_driver_name or '',
            report.vehicle_b_driver_age if report.vehicle_b_driver_age else '',
            report.fatal_injuries,
            report.serious_injuries,
            report.minor_injuries,
            report.total_injuries,
            report.officer_name,
            report.officer_badge_number or '',
            report.created_at
        ])
    
    return response





class CrashReportViewSet(viewsets.ModelViewSet):
    """ViewSet for crash reports with enhanced functionality"""
    queryset = CrashReport.objects.all()
    serializer_class = CrashReportSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow anonymous access for testing
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'priority', 'date', 'location_city']
    search_fields = ['report_number', 'location_city', 'location_road', 'officer_name']
    ordering_fields = ['date', 'created_at', 'updated_at', 'priority']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Filter queryset based on user role and permissions"""
        queryset = super().get_queryset()
        
        # Filter by user role
        if hasattr(self.request.user, 'userprofile'):
            profile = self.request.user.userprofile
            if profile.role == 'POLICE_OFFICER':
                # Police officers can only see their own reports
                queryset = queryset.filter(created_by=self.request.user)
            elif profile.role == 'INSURANCE_AGENT':
                # Insurance agents can see reports related to their company
                # This would need to be customized based on company relationships
                pass
            elif profile.role in ['ADMIN', 'SUPERVISOR']:
                # Admins and supervisors can see all reports
                pass
        
        return queryset.select_related('created_by', 'reviewed_by')
    
    def get_serializer_class(self):
        """Use different serializers for different actions"""
        if self.action == 'list':
            return CrashReportListSerializer
        elif self.action in ['update', 'partial_update']:
            return CrashReportUpdateSerializer
        return CrashReportSerializer
    
    def perform_create(self, serializer):
        """Create crash report with audit logging"""
        crash_report = serializer.save()
        
        # Log the creation
        AuditService.log_crash_report_change(
            user=self.request.user,
            crash_report=crash_report,
            action='CREATE',
            request=self.request
        )
        
        # Send notifications if needed
        if crash_report.status == 'SUBMITTED':
            EmailService.notify_insurance_companies(crash_report)
            EmailService.notify_supervisors(crash_report)
    
    def perform_update(self, serializer):
        """Update crash report with audit logging"""
        old_values = {
            'status': serializer.instance.status,
            'priority': serializer.instance.priority,
            'notes': serializer.instance.notes
        }
        
        crash_report = serializer.save()
        
        # Log the update
        AuditService.log_crash_report_change(
            user=self.request.user,
            crash_report=crash_report,
            action='UPDATE',
            old_values=old_values,
            new_values=serializer.validated_data,
            request=self.request
        )
    
    def perform_destroy(self, instance):
        """Delete crash report with audit logging"""
        # Log the deletion
        AuditService.log_crash_report_change(
            user=self.request.user,
            crash_report=instance,
            action='DELETE',
            request=self.request
        )
        
        instance.delete()
    
    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        """Submit a crash report for review"""
        crash_report = self.get_object()
        
        if crash_report.status != 'DRAFT':
            return Response(
                {'error': 'Only draft reports can be submitted'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        crash_report.status = 'SUBMITTED'
        crash_report.submitted_at = timezone.now()
        crash_report.save()
        
        # Send notifications
        EmailService.notify_insurance_companies(crash_report)
        EmailService.notify_supervisors(crash_report)
        
        # Log the submission
        AuditService.log_crash_report_change(
            user=request.user,
            crash_report=crash_report,
            action='SUBMIT',
            request=request
        )
        
        return Response({'status': 'Report submitted successfully'})
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve a crash report"""
        crash_report = self.get_object()
        
        if crash_report.status != 'SUBMITTED':
            return Response(
                {'error': 'Only submitted reports can be approved'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        crash_report.status = 'APPROVED'
        crash_report.reviewed_by = request.user
        crash_report.reviewed_at = timezone.now()
        crash_report.review_notes = request.data.get('review_notes', '')
        crash_report.save()
        
        # Log the approval
        AuditService.log_crash_report_change(
            user=request.user,
            crash_report=crash_report,
            action='APPROVE',
            request=request
        )
        
        return Response({'status': 'Report approved successfully'})
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """Reject a crash report"""
        crash_report = self.get_object()
        
        if crash_report.status != 'SUBMITTED':
            return Response(
                {'error': 'Only submitted reports can be rejected'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        crash_report.status = 'REJECTED'
        crash_report.reviewed_by = request.user
        crash_report.reviewed_at = timezone.now()
        crash_report.review_notes = request.data.get('review_notes', '')
        crash_report.save()
        
        # Log the rejection
        AuditService.log_crash_report_change(
            user=request.user,
            crash_report=crash_report,
            action='REJECT',
            request=request
        )
        
        return Response({'status': 'Report rejected successfully'})
    
    @action(detail=False, methods=['post'])
    def bulk_action(self, request):
        """Perform bulk actions on multiple reports"""
        serializer = BulkActionSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        action_type = serializer.validated_data['action']
        report_ids = serializer.validated_data['report_ids']
        additional_data = serializer.validated_data.get('additional_data', {})
        
        reports = CrashReport.objects.filter(id__in=report_ids)
        
        if action_type == 'approve':
            reports.update(
                status='APPROVED',
                reviewed_by=request.user,
                reviewed_at=timezone.now()
            )
        elif action_type == 'reject':
            reports.update(
                status='REJECTED',
                reviewed_by=request.user,
                reviewed_at=timezone.now()
            )
        elif action_type == 'delete':
            reports.delete()
        elif action_type == 'export':
            return self.export_reports(request, reports)
        elif action_type == 'notify':
            for report in reports:
                EmailService.notify_insurance_companies(report)
                EmailService.notify_supervisors(report)
        
        return Response({'status': f'Bulk action {action_type} completed successfully'})
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """Advanced search with filters"""
        serializer = SearchFilterSerializer(data=request.query_params)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        filters = serializer.validated_data
        query = filters.pop('query', '')
        page = filters.pop('page', 1)
        page_size = filters.pop('page_size', 20)
        ordering = filters.pop('ordering', '-created_at')
        
        queryset = SearchService.search_reports(query, filters)
        queryset = queryset.order_by(ordering)
        
        # Pagination
        start = (page - 1) * page_size
        end = start + page_size
        
        results = queryset[start:end]
        serializer = CrashReportListSerializer(results, many=True)
        
        return Response({
            'results': serializer.data,
            'count': queryset.count(),
            'total_pages': (queryset.count() + page_size - 1) // page_size,
            'current_page': page,
            'has_next': end < queryset.count(),
            'has_previous': page > 1
        })
    
    @action(detail=False, methods=['get'])
    def search_advanced(self, request):
        """Advanced search endpoint - redirects to search method"""
        return self.search(request)
    
    @action(detail=False, methods=['get'])
    def download_csv_action(self, request):
        """Export crash reports to CSV"""
        print("DEBUG: Export method called")
        queryset = self.filter_queryset(self.get_queryset())
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="crash_reports_{datetime.now().strftime("%Y%m%d")}.csv"'
        
        writer = csv.writer(response)
        writer.writerow([
            'Report Number', 'Date', 'Location', 'Status', 'Priority',
            'Vehicle A Driver', 'Vehicle B Driver', 'Total Injuries',
            'Officer Name', 'Created At'
        ])
        
        for report in queryset:
            writer.writerow([
                report.report_number,
                report.date,
                f"{report.location_city}, {report.location_road}",
                report.status,
                report.priority,
                report.vehicle_a_driver_name,
                report.vehicle_b_driver_name,
                report.total_injuries,
                report.officer_name,
                report.created_at
            ])
        
        return response

    @action(detail=True, methods=['get'])
    def download_pdf(self, request, pk=None):
        """Generate and download PDF report"""
        crash_report = self.get_object()
        
        # Create a temporary file
        import tempfile
        import os
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
            output_path = tmp.name
            
        try:
            # Generate PDF
            from .services import PDFGenerator
            generator = PDFGenerator(crash_report)
            generator.generate_pdf(output_path)
            
            # Serve the file
            with open(output_path, 'rb') as f:
                pdf_content = f.read()
                
            response = HttpResponse(pdf_content, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="crash_report_{crash_report.report_number}.pdf"'
            return response
            
        except Exception as e:
            return Response(
                {'error': f'Failed to generate PDF: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        finally:
            # Clean up temporary file
            if os.path.exists(output_path):
                os.remove(output_path)


class FileAttachmentViewSet(viewsets.ModelViewSet):
    """ViewSet for file attachments"""
    queryset = FileAttachment.objects.all()
    serializer_class = FileAttachmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    
    def get_queryset(self):
        """Filter attachments based on user permissions"""
        queryset = super().get_queryset()
        
        # Users can only see attachments for reports they have access to
        if hasattr(self.request.user, 'userprofile'):
            profile = self.request.user.userprofile
            if profile.role == 'POLICE_OFFICER':
                queryset = queryset.filter(crash_report__created_by=self.request.user)
        
        return queryset.select_related('crash_report', 'uploaded_by')
    
    def perform_create(self, serializer):
        """Create file attachment with proper file handling"""
        file_obj = self.request.FILES.get('file')
        if not file_obj:
            raise ValueError("No file provided")
        
        crash_report_id = self.request.data.get('crash_report')
        crash_report = get_object_or_404(CrashReport, id=crash_report_id)
        
        attachment = FileService.create_attachment(
            crash_report=crash_report,
            file=file_obj,
            uploaded_by=self.request.user,
            description=self.request.data.get('description', '')
        )
        
        if not attachment:
            raise ValueError("Failed to create attachment")
        
        return attachment


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for notifications (read-only)"""
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['notification_type', 'is_sent', 'crash_report']
    ordering = ['-sent_at']
    
    def get_queryset(self):
        """Filter notifications based on user"""
        return super().get_queryset().filter(
            recipient_email=self.request.user.email
        ).select_related('crash_report')
    
    @action(detail=True, methods=['post'])
    def resend(self, request, pk=None):
        """Resend a notification"""
        notification = self.get_object()
        
        if EmailService.send_notification(notification):
            return Response({'status': 'Notification resent successfully'})
        else:
            return Response(
                {'error': 'Failed to resend notification'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class StatisticsViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for crash statistics"""
    queryset = CrashStatistics.objects.all()
    serializer_class = StatisticsSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow anonymous access for testing
    ordering = ['-date']
    
    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        """Get dashboard data"""
        data = StatisticsService.get_dashboard_data()
        return Response(data)
    
    @action(detail=False, methods=['post'])
    def generate_daily(self, request):
        """Generate daily statistics for a specific date"""
        date_str = request.data.get('date')
        if date_str:
            try:
                date = datetime.strptime(date_str, '%Y-%m-%d').date()
                stats = StatisticsService.generate_daily_statistics(date)
                if stats:
                    return Response(StatisticsSerializer(stats).data)
                else:
                    return Response(
                        {'error': 'Failed to generate statistics'},
                        status=status.HTTP_500_INTERNAL_SERVER_ERROR
                    )
            except ValueError:
                return Response(
                    {'error': 'Invalid date format. Use YYYY-MM-DD'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        else:
            # Generate for today
            stats = StatisticsService.generate_daily_statistics()
            if stats:
                return Response(StatisticsSerializer(stats).data)
            else:
                return Response(
                    {'error': 'Failed to generate statistics'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )


class InsuranceCompanyViewSet(viewsets.ModelViewSet):
    """ViewSet for insurance companies"""
    queryset = InsuranceCompany.objects.all()
    serializer_class = InsuranceCompanySerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'contact_person', 'email']
    
    def get_queryset(self):
        """Filter companies based on user role"""
        queryset = super().get_queryset()
        
        if hasattr(self.request.user, 'userprofile'):
            profile = self.request.user.userprofile
            if profile.role == 'INSURANCE_AGENT':
                # Insurance agents can only see their own company
                # This would need to be customized based on company relationships
                pass
        
        return queryset


class UserProfileViewSet(viewsets.ModelViewSet):
    """ViewSet for user profiles"""
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'badge_number']
    ordering = ['user__username']
    
    def get_queryset(self):
        """Filter profiles based on user permissions"""
        queryset = super().get_queryset()
        
        if hasattr(self.request.user, 'userprofile'):
            profile = self.request.user.userprofile
            if profile.role == 'POLICE_OFFICER':
                # Police officers can only see their own profile
                queryset = queryset.filter(user=self.request.user)
            elif profile.role == 'INSURANCE_AGENT':
                # Insurance agents have limited access
                pass
        
        return queryset.select_related('user')


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for audit logs (read-only)"""
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['action', 'model_name', 'user']
    ordering = ['-timestamp']
    
    def get_queryset(self):
        """Filter audit logs based on user permissions"""
        queryset = super().get_queryset()
        
        if hasattr(self.request.user, 'userprofile'):
            profile = self.request.user.userprofile
            if profile.role == 'POLICE_OFFICER':
                # Police officers can only see their own audit logs
                queryset = queryset.filter(user=self.request.user)
        
        return queryset.select_related('user')


class SystemSettingsViewSet(viewsets.ModelViewSet):
    """ViewSet for system settings"""
    queryset = SystemSettings.objects.all()
    serializer_class = SystemSettingsSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter settings based on user permissions"""
        queryset = super().get_queryset()
        
        if hasattr(self.request.user, 'userprofile'):
            profile = self.request.user.userprofile
            if profile.role not in ['ADMIN', 'SUPERVISOR']:
                # Only admins and supervisors can see system settings
                queryset = queryset.filter(is_public=True)
        
        return queryset


class ReportTemplateViewSet(viewsets.ModelViewSet):
    """ViewSet for report templates"""
    queryset = ReportTemplate.objects.all()
    serializer_class = ReportTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'description']
    
    def get_queryset(self):
        """Filter templates based on user permissions"""
        return super().get_queryset().filter(is_active=True) 