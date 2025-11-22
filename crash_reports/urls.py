from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'reports', views.CrashReportViewSet, basename='crashreport')
router.register(r'notifications', views.NotificationViewSet, basename='notification')
router.register(r'statistics', views.StatisticsViewSet, basename='statistics')
router.register(r'insurance-companies', views.InsuranceCompanyViewSet, basename='insurancecompany')
router.register(r'user-profiles', views.UserProfileViewSet, basename='userprofile')
router.register(r'audit-logs', views.AuditLogViewSet, basename='auditlog')
router.register(r'file-attachments', views.FileAttachmentViewSet, basename='fileattachment')
router.register(r'system-settings', views.SystemSettingsViewSet, basename='systemsettings')
router.register(r'report-templates', views.ReportTemplateViewSet, basename='reporttemplate')

urlpatterns = [
    # Custom endpoints that must come BEFORE the router to avoid shadowing
    path('reports/download-csv/', views.export_reports_csv, name='export-reports'),
    path('reports/search/', views.CrashReportViewSet.as_view({'get': 'search'}), name='search-reports'),
    path('reports/search_advanced/', views.CrashReportViewSet.as_view({'get': 'search_advanced'}), name='search-advanced-reports'),
    path('reports/bulk-action/', views.CrashReportViewSet.as_view({'post': 'bulk_action'}), name='bulk-action'),

    # Router URLs (these will be at /api/reports/, /api/statistics/, etc.)
    path('', include(router.urls)),
] 