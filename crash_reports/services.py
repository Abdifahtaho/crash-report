import os
from datetime import datetime, timedelta
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import json
from .models import CrashReport, Notification, CrashStatistics, InsuranceCompany, UserProfile, AuditLog, FileAttachment
import logging
# PermissionError is a built-in Python exception, not from Django
from django.db.models import Q, Count, Sum
from django.utils import timezone

logger = logging.getLogger(__name__)


class PDFGenerator:
    """Generate PDF crash reports"""
    
    def __init__(self, crash_report):
        self.crash_report = crash_report
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        """Setup custom paragraph styles"""
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        )
        
        self.section_style = ParagraphStyle(
            'SectionTitle',
            parent=self.styles['Heading2'],
            fontSize=12,
            spaceAfter=12,
            spaceBefore=20,
            textColor=colors.darkblue
        )
        
        self.normal_style = self.styles['Normal']
    
    def generate_pdf(self, output_path):
        """Generate complete PDF report"""
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        story = []
        
        # Header
        story.append(Paragraph("CRASH REPORT FORM", self.title_style))
        story.append(Spacer(1, 20))
        
        # Basic Information
        story.extend(self.add_basic_information())
        story.append(Spacer(1, 20))
        
        # Environmental Conditions
        story.extend(self.add_environmental_conditions())
        story.append(Spacer(1, 20))
        
        # Collision Information
        story.extend(self.add_collision_information())
        story.append(Spacer(1, 20))
        
        # Vehicle Information
        story.extend(self.add_vehicle_information())
        story.append(Spacer(1, 20))
        
        # Injuries
        story.extend(self.add_injuries_information())
        story.append(Spacer(1, 20))
        
        # Roadway Conditions
        story.extend(self.add_roadway_conditions())
        story.append(Spacer(1, 20))
        
        # Officer Information
        story.extend(self.add_officer_information())
        story.append(Spacer(1, 20))
        
        # Diagram
        if self.crash_report.diagram:
            story.extend(self.add_diagram())
        
        # Build PDF
        doc.build(story)
        return output_path
    
    def add_basic_information(self):
        """Add basic information section"""
        elements = []
        elements.append(Paragraph("GENERAL INFORMATION", self.section_style))
        
        data = [
            ['Date:', str(self.crash_report.date)],
            ['Time:', str(self.crash_report.time) if self.crash_report.time else 'N/A'],
            ['Location:', f"{self.crash_report.location_city}, {self.crash_report.location_road}"],
            ['Landmark:', self.crash_report.location_landmark or 'N/A'],
            ['Report Number:', self.crash_report.report_number],
        ]
        
        table = Table(data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        elements.append(table)
        return elements
    
    def add_environmental_conditions(self):
        """Add environmental conditions section"""
        elements = []
        elements.append(Paragraph("ENVIRONMENTAL/WEATHER CONDITIONS", self.section_style))
        
        conditions = ', '.join(self.crash_report.environmental_conditions) if self.crash_report.environmental_conditions else 'None specified'
        elements.append(Paragraph(f"Conditions: {conditions}", self.normal_style))
        
        if self.crash_report.weather_temperature:
            elements.append(Paragraph(f"Temperature: {self.crash_report.weather_temperature}°C", self.normal_style))
        
        return elements
    
    def add_collision_information(self):
        """Add collision type information"""
        elements = []
        elements.append(Paragraph("TYPE OF COLLISION", self.section_style))
        
        collision_types = ', '.join(self.crash_report.collision_type) if self.crash_report.collision_type else 'None specified'
        elements.append(Paragraph(f"Collision Type: {collision_types}", self.normal_style))
        
        return elements
    
    def add_vehicle_information(self):
        """Add vehicle information section"""
        elements = []
        elements.append(Paragraph("VEHICLES INVOLVED", self.section_style))
        
        # Vehicle A
        elements.append(Paragraph("VEHICLE A:", self.normal_style))
        vehicle_a_data = [
            ['Type:', self.crash_report.vehicle_a_type],
            ['License Plate:', self.crash_report.vehicle_a_license_plate],
            ['Driver Name:', self.crash_report.vehicle_a_driver_name],
            ['Gender:', self.crash_report.vehicle_a_driver_gender],
            ['Seat Belt:', self.crash_report.vehicle_a_seat_belt],
            ['Insurance:', self.crash_report.vehicle_a_insurance or 'N/A'],
        ]
        
        table_a = Table(vehicle_a_data, colWidths=[2*inch, 4*inch])
        table_a.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(table_a)
        elements.append(Spacer(1, 12))
        
        # Vehicle B
        elements.append(Paragraph("VEHICLE B:", self.normal_style))
        vehicle_b_data = [
            ['Type:', self.crash_report.vehicle_b_type],
            ['License Plate:', self.crash_report.vehicle_b_license_plate],
            ['Driver Name:', self.crash_report.vehicle_b_driver_name],
            ['Age:', str(self.crash_report.vehicle_b_driver_age)],
            ['License:', self.crash_report.vehicle_b_driver_license],
            ['Condition:', self.crash_report.vehicle_b_driver_condition],
            ['Insurance:', self.crash_report.vehicle_b_insurance or 'N/A'],
        ]
        
        table_b = Table(vehicle_b_data, colWidths=[2*inch, 4*inch])
        table_b.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(table_b)
        
        return elements
    
    def add_injuries_information(self):
        """Add injuries information section"""
        elements = []
        elements.append(Paragraph("INJURED PERSONS", self.section_style))
        
        injuries_data = [
            ['Fatal Injuries:', str(self.crash_report.fatal_injuries)],
            ['Serious Injuries:', str(self.crash_report.serious_injuries)],
            ['Minor Injuries:', str(self.crash_report.minor_injuries)],
            ['Total Occupants:', str(self.crash_report.total_occupants)],
            ['Total Injuries:', str(self.crash_report.total_injuries)],
        ]
        
        table = Table(injuries_data, colWidths=[2*inch, 1*inch])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        elements.append(table)
        return elements
    
    def add_roadway_conditions(self):
        """Add roadway conditions section"""
        elements = []
        elements.append(Paragraph("ROADWAY CONDITIONS", self.section_style))
        
        conditions = ', '.join(self.crash_report.roadway_conditions) if self.crash_report.roadway_conditions else 'None specified'
        elements.append(Paragraph(f"Conditions: {conditions}", self.normal_style))
        
        if self.crash_report.speed_limit:
            elements.append(Paragraph(f"Speed Limit: {self.crash_report.speed_limit} mph", self.normal_style))
        
        if self.crash_report.estimated_speed:
            elements.append(Paragraph(f"Estimated Speed: {self.crash_report.estimated_speed} mph", self.normal_style))
        
        return elements
    
    def add_officer_information(self):
        """Add officer information section"""
        elements = []
        elements.append(Paragraph("REPORTING OFFICER", self.section_style))
        
        officer_data = [
            ['Name:', self.crash_report.officer_name],
            ['Badge Number:', self.crash_report.officer_badge_number],
            ['Phone:', self.crash_report.officer_phone or 'N/A'],
            ['Email:', self.crash_report.officer_email or 'N/A'],
        ]
        
        table = Table(officer_data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        elements.append(table)
        return elements
    
    def add_diagram(self):
        """Add diagram to PDF"""
        elements = []
        elements.append(Paragraph("CRASH DIAGRAM", self.section_style))
        
        try:
            img = Image(self.crash_report.diagram.path, width=4*inch, height=3*inch)
            elements.append(img)
        except:
            elements.append(Paragraph("Diagram not available", self.normal_style))
        
        return elements


class EmailService:
    """Service for handling email notifications"""
    
    @staticmethod
    def send_notification(notification):
        """Send a single notification email"""
        try:
            # Render email template
            context = {
                'notification': notification,
                'crash_report': notification.crash_report,
                'recipient_name': notification.recipient_name
            }
            
            html_message = render_to_string('emails/notification.html', context)
            plain_message = render_to_string('emails/notification.txt', context)
            
            # Send email
            send_mail(
                subject=notification.subject,
                message=plain_message,
                html_message=html_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[notification.recipient_email],
                fail_silently=False
            )
            
            # Update notification status
            notification.is_sent = True
            notification.save()
            
            logger.info(f"Notification sent successfully: {notification.id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send notification {notification.id}: {e}")
            notification.error_message = str(e)
            notification.retry_count += 1
            notification.save()
            return False
    
    @staticmethod
    def notify_insurance_companies(crash_report):
        """Send notifications to relevant insurance companies"""
        try:
            # Find insurance companies for vehicles involved
            insurance_companies = set()
            
            if crash_report.vehicle_a_insurance:
                insurance_companies.add(crash_report.vehicle_a_insurance)
            if crash_report.vehicle_b_insurance:
                insurance_companies.add(crash_report.vehicle_b_insurance)
            
            # Create notifications for each insurance company
            for company_name in insurance_companies:
                try:
                    company = InsuranceCompany.objects.filter(
                        name__icontains=company_name,
                        is_active=True
                    ).first()
                    
                    if company:
                        notification = Notification.objects.create(
                            crash_report=crash_report,
                            recipient_email=company.email,
                            recipient_name=company.contact_person or company.name,
                            subject=f"Crash Report Notification - {crash_report.report_number}",
                            message=f"A new crash report has been filed that may involve your company.",
                            notification_type='INSURANCE_NOTIFICATION'
                        )
                        
                        # Send notification
                        EmailService.send_notification(notification)
                        
                except Exception as e:
                    logger.error(f"Failed to notify insurance company {company_name}: {e}")
                    
        except Exception as e:
            logger.error(f"Failed to notify insurance companies for report {crash_report.id}: {e}")
    
    @staticmethod
    def notify_supervisors(crash_report):
        """Send notifications to supervisors for high-priority reports"""
        try:
            if crash_report.priority in ['HIGH', 'URGENT'] or crash_report.fatal_injuries > 0:
                supervisors = UserProfile.objects.filter(
                    role='SUPERVISOR',
                    is_active=True
                )
                
                for supervisor in supervisors:
                    notification = Notification.objects.create(
                        crash_report=crash_report,
                        recipient_email=supervisor.user.email,
                        recipient_name=f"{supervisor.user.first_name} {supervisor.user.last_name}",
                        subject=f"High Priority Crash Report - {crash_report.report_number}",
                        message=f"A high priority crash report requires your attention.",
                        notification_type='SUPERVISOR_ALERT'
                    )
                    
                    # Send notification
                    EmailService.send_notification(notification)
                    
        except Exception as e:
            logger.error(f"Failed to notify supervisors for report {crash_report.id}: {e}")


class AuditService:
    """Service for audit logging"""
    
    @staticmethod
    def log_action(user, action, model_name, object_id, old_values=None, new_values=None, request=None):
        """Log an action for audit purposes"""
        try:
            audit_log = AuditLog.objects.create(
                user=user if user and user.is_authenticated else None,
                action=action,
                model_name=model_name,
                object_id=str(object_id),
                old_values=old_values or {},
                new_values=new_values or {},
                ip_address=request.META.get('REMOTE_ADDR') if request else None,
                user_agent=request.META.get('HTTP_USER_AGENT') if request else None
            )
            
            logger.info(f"Audit log created: {audit_log.id}")
            return audit_log
            
        except Exception as e:
            logger.error(f"Failed to create audit log: {e}")
            return None
    
    @staticmethod
    def log_crash_report_change(user, crash_report, action, old_values=None, new_values=None, request=None):
        """Log changes to crash reports"""
        return AuditService.log_action(
            user=user,
            action=action,
            model_name='CrashReport',
            object_id=crash_report.id,
            old_values=old_values,
            new_values=new_values,
            request=request
        )


class StatisticsService:
    """Service for generating crash statistics"""
    
    @staticmethod
    def generate_daily_statistics(date=None):
        """Generate statistics for a specific date"""
        if date is None:
            date = timezone.now().date()
        
        try:
            # Get reports for the date
            reports = CrashReport.objects.filter(date=date)
            
            # Calculate statistics
            stats = {
                'total_reports': reports.count(),
                'fatal_injuries': reports.aggregate(total=Sum('fatal_injuries'))['total'] or 0,
                'serious_injuries': reports.aggregate(total=Sum('serious_injuries'))['total'] or 0,
                'minor_injuries': reports.aggregate(total=Sum('minor_injuries'))['total'] or 0,
                'vehicle_collisions': reports.filter(collision_type__contains=['VEHICLE_COLLISION']).count(),
                'pedestrian_collisions': reports.filter(collision_type__contains=['VEHICLE_PEDESTRIAN']).count(),
                'bicycle_collisions': reports.filter(collision_type__contains=['VEHICLE_BICYCLE']).count(),
                'animal_collisions': reports.filter(collision_type__contains=['VEHICLE_ANIMAL']).count(),
            }
            
            # Create or update statistics
            crash_stats, created = CrashStatistics.objects.update_or_create(
                date=date,
                defaults=stats
            )
            
            logger.info(f"Daily statistics generated for {date}: {stats}")
            return crash_stats
            
        except Exception as e:
            logger.error(f"Failed to generate daily statistics for {date}: {e}")
            return None
    
    @staticmethod
    def generate_weekly_statistics(start_date=None):
        """Generate weekly statistics"""
        if start_date is None:
            start_date = timezone.now().date() - timedelta(days=7)
        
        end_date = start_date + timedelta(days=6)
        
        try:
            reports = CrashReport.objects.filter(date__range=[start_date, end_date])
            
            stats = {
                'total_reports': reports.count(),
                'fatal_injuries': reports.aggregate(total=Sum('fatal_injuries'))['total'] or 0,
                'serious_injuries': reports.aggregate(total=Sum('serious_injuries'))['total'] or 0,
                'minor_injuries': reports.aggregate(total=Sum('minor_injuries'))['total'] or 0,
                'by_status': dict(reports.values_list('status').annotate(count=Count('id'))),
                'by_priority': dict(reports.values_list('priority').annotate(count=Count('id'))),
                'by_location': dict(reports.values_list('location_city').annotate(count=Count('id'))),
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to generate weekly statistics: {e}")
            return None
    
    @staticmethod
    def get_dashboard_data():
        """Get data for dashboard display"""
        try:
            today = timezone.now().date()
            last_30_days = today - timedelta(days=30)
            
            # Recent reports
            recent_reports = CrashReport.objects.filter(
                created_at__date__gte=last_30_days
            ).order_by('-created_at')[:10]
            
            # Injury statistics
            injury_stats = CrashReport.objects.filter(
                date__gte=last_30_days
            ).aggregate(
                total_injuries=Sum('fatal_injuries') + Sum('serious_injuries') + Sum('minor_injuries'),
                fatal_injuries=Sum('fatal_injuries'),
                serious_injuries=Sum('serious_injuries'),
                minor_injuries=Sum('minor_injuries')
            )
            
            # Status distribution
            status_distribution = CrashReport.objects.filter(
                date__gte=last_30_days
            ).values('status').annotate(count=Count('id'))
            
            # Location hotspots
            location_hotspots = CrashReport.objects.filter(
                date__gte=last_30_days
            ).values('location_city').annotate(count=Count('id')).order_by('-count')[:5]
            
            # Convert QuerySets to lists for JSON serialization
            recent_reports_data = []
            for report in recent_reports:
                recent_reports_data.append({
                    'id': str(report.id),
                    'report_number': report.report_number,
                    'date': report.date.isoformat() if report.date else None,
                    'created_at': report.created_at.isoformat() if report.created_at else None,
                    'location_city': report.location_city,
                    'location_road': report.location_road,
                    'status': report.status,
                    'fatal_injuries': report.fatal_injuries,
                    'serious_injuries': report.serious_injuries,
                    'minor_injuries': report.minor_injuries
                })
            
            return {
                'recent_reports': recent_reports_data,
                'injury_stats': injury_stats,
                'status_distribution': list(status_distribution),
                'location_hotspots': list(location_hotspots),
                'total_reports_30_days': CrashReport.objects.filter(date__gte=last_30_days).count()
            }
            
        except Exception as e:
            logger.error(f"Failed to get dashboard data: {e}")
            return {}


class FileService:
    """Service for file management"""
    
    @staticmethod
    def create_attachment(crash_report, file, uploaded_by, description=""):
        """Create a file attachment for a crash report"""
        try:
            attachment = FileAttachment.objects.create(
                crash_report=crash_report,
                file=file,
                filename=file.name,
                file_type=file.content_type or 'unknown',
                file_size=file.size,
                uploaded_by=uploaded_by,
                description=description
            )
            
            logger.info(f"File attachment created: {attachment.id}")
            return attachment
            
        except Exception as e:
            logger.error(f"Failed to create file attachment: {e}")
            return None
    
    @staticmethod
    def delete_attachment(attachment_id, user):
        """Delete a file attachment"""
        try:
            attachment = FileAttachment.objects.get(id=attachment_id)
            
            # Check permissions
            if attachment.uploaded_by != user and not user.is_staff:
                raise PermissionError("You don't have permission to delete this attachment")
            
            attachment.delete()
            logger.info(f"File attachment deleted: {attachment_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete file attachment {attachment_id}: {e}")
            return False


class SearchService:
    """Service for advanced search functionality"""
    
    @staticmethod
    def search_reports(query, filters=None):
        """Search crash reports with advanced filtering"""
        try:
            queryset = CrashReport.objects.all()
            
            # Text search
            if query:
                queryset = queryset.filter(
                    Q(report_number__icontains=query) |
                    Q(location_city__icontains=query) |
                    Q(location_road__icontains=query) |
                    Q(officer_name__icontains=query) |
                    Q(vehicle_a_driver_name__icontains=query) |
                    Q(vehicle_b_driver_name__icontains=query) |
                    Q(notes__icontains=query)
                )
            
            # Apply filters
            if filters:
                if filters.get('date_from'):
                    queryset = queryset.filter(date__gte=filters['date_from'])
                if filters.get('date_to'):
                    queryset = queryset.filter(date__lte=filters['date_to'])
                if filters.get('status'):
                    queryset = queryset.filter(status=filters['status'])
                if filters.get('priority'):
                    queryset = queryset.filter(priority=filters['priority'])
                if filters.get('location'):
                    queryset = queryset.filter(
                        Q(location_city__icontains=filters['location']) |
                        Q(location_road__icontains=filters['location'])
                    )
                if filters.get('injury_severity'):
                    if filters['injury_severity'] == 'FATAL':
                        queryset = queryset.filter(fatal_injuries__gt=0)
                    elif filters['injury_severity'] == 'SERIOUS':
                        queryset = queryset.filter(serious_injuries__gt=0)
                    elif filters['injury_severity'] == 'MINOR':
                        queryset = queryset.filter(minor_injuries__gt=0)
                    elif filters['injury_severity'] == 'NO_INJURY':
                        queryset = queryset.filter(
                            fatal_injuries=0,
                            serious_injuries=0,
                            minor_injuries=0
                        )
            
            # Ordering
            ordering = filters.get('ordering', '-created_at') if filters else '-created_at'
            if ordering:
                queryset = queryset.order_by(ordering)
            
            return queryset
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return CrashReport.objects.none() 