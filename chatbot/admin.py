from django.contrib import admin
from .models import ChatSession, ChatMessage, ChatbotKnowledge, ChatbotAnalytics


@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'title', 'created_at', 'updated_at', 'is_active', 'message_count']
    list_filter = ['is_active', 'created_at', 'updated_at']
    search_fields = ['user__username', 'user__email', 'title']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['-updated_at']
    
    def message_count(self, obj):
        return obj.messages.count()
    message_count.short_description = 'Messages'


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['id', 'session', 'message_type', 'content_preview', 'timestamp', 'confidence_score']
    list_filter = ['message_type', 'timestamp', 'confidence_score']
    search_fields = ['content', 'session__user__username']
    readonly_fields = ['id', 'timestamp']
    ordering = ['-timestamp']
    
    def content_preview(self, obj):
        return obj.content[:100] + '...' if len(obj.content) > 100 else obj.content
    content_preview.short_description = 'Content'


@admin.register(ChatbotKnowledge)
class ChatbotKnowledgeAdmin(admin.ModelAdmin):
    list_display = ['id', 'knowledge_type', 'question_preview', 'priority', 'is_active', 'created_at']
    list_filter = ['knowledge_type', 'is_active', 'priority', 'created_at']
    search_fields = ['question', 'answer', 'keywords']
    readonly_fields = ['id', 'created_at', 'updated_at']
    ordering = ['-priority', '-updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('knowledge_type', 'question', 'answer', 'is_active')
        }),
        ('Advanced Settings', {
            'fields': ('keywords', 'related_model', 'priority'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def question_preview(self, obj):
        return obj.question[:80] + '...' if len(obj.question) > 80 else obj.question
    question_preview.short_description = 'Question'
    
    actions = ['activate_knowledge', 'deactivate_knowledge', 'increase_priority', 'decrease_priority']
    
    def activate_knowledge(self, request, queryset):
        queryset.update(is_active=True)
        self.message_user(request, f"{queryset.count()} knowledge entries activated.")
    activate_knowledge.short_description = "Activate selected knowledge entries"
    
    def deactivate_knowledge(self, request, queryset):
        queryset.update(is_active=False)
        self.message_user(request, f"{queryset.count()} knowledge entries deactivated.")
    deactivate_knowledge.short_description = "Deactivate selected knowledge entries"
    
    def increase_priority(self, request, queryset):
        for obj in queryset:
            obj.priority += 1
            obj.save()
        self.message_user(request, f"Priority increased for {queryset.count()} knowledge entries.")
    increase_priority.short_description = "Increase priority for selected entries"
    
    def decrease_priority(self, request, queryset):
        for obj in queryset:
            obj.priority = max(1, obj.priority - 1)
            obj.save()
        self.message_user(request, f"Priority decreased for {queryset.count()} knowledge entries.")
    decrease_priority.short_description = "Decrease priority for selected entries"


@admin.register(ChatbotAnalytics)
class ChatbotAnalyticsAdmin(admin.ModelAdmin):
    list_display = ['id', 'session', 'total_messages', 'user_messages', 'bot_messages', 'user_satisfaction', 'created_at']
    list_filter = ['user_satisfaction', 'created_at']
    search_fields = ['session__user__username', 'session__title']
    readonly_fields = ['id', 'created_at', 'session_duration']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Session Information', {
            'fields': ('session', 'total_messages', 'user_messages', 'bot_messages')
        }),
        ('User Feedback', {
            'fields': ('user_satisfaction',)
        }),
        ('Timing', {
            'fields': ('session_duration', 'created_at')
        }),
    )
    
    def has_add_permission(self, request):
        return False  # Analytics are created automatically
    
    def has_change_permission(self, request, obj=None):
        return False  # Analytics are read-only


# Custom admin actions and views
class ChatbotAdminSite(admin.AdminSite):
    site_header = "Crash Report Chatbot Administration"
    site_title = "Chatbot Admin"
    index_title = "Chatbot Management"

    def get_app_list(self, request):
        app_list = super().get_app_list(request)
        # Add custom dashboard items
        return app_list


# Register custom admin site if needed
# admin_site = ChatbotAdminSite(name='chatbot_admin')
# admin_site.register(ChatSession, ChatSessionAdmin)
# admin_site.register(ChatMessage, ChatMessageAdmin)
# admin_site.register(ChatbotKnowledge, ChatbotKnowledgeAdmin)
# admin_site.register(ChatbotAnalytics, ChatbotAnalyticsAdmin)
