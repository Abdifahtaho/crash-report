from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from crash_reports.models import CrashReport
import uuid


class ChatSession(models.Model):
    """Chat session for a user"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_sessions', null=True, blank=True)
    title = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        username = self.user.username if self.user else "Anonymous"
        return f"Chat Session {self.id} - {username}"


class ChatMessage(models.Model):
    """Individual chat message"""
    MESSAGE_TYPES = [
        ('USER', 'User Message'),
        ('BOT', 'Bot Response'),
        ('SYSTEM', 'System Message'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPES, default='USER')
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    # Context information for crash report related queries
    related_crash_report = models.ForeignKey(
        CrashReport, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='chat_messages'
    )
    
    # Metadata for bot responses
    confidence_score = models.FloatField(null=True, blank=True)
    suggested_actions = models.JSONField(default=list, blank=True)
    
    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"{self.message_type}: {self.content[:50]}..."


class ChatbotKnowledge(models.Model):
    """Knowledge base for the chatbot"""
    KNOWLEDGE_TYPES = [
        ('FAQ', 'Frequently Asked Question'),
        ('PROCEDURE', 'Procedure/Process'),
        ('FIELD_INFO', 'Field Information'),
        ('VALIDATION', 'Validation Rules'),
        ('GENERAL', 'General Information'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    knowledge_type = models.CharField(max_length=20, choices=KNOWLEDGE_TYPES)
    question = models.TextField()
    answer = models.TextField()
    keywords = models.JSONField(default=list, help_text="List of keywords for matching")
    related_model = models.CharField(max_length=50, blank=True, help_text="Related Django model if applicable")
    priority = models.IntegerField(default=1, help_text="Priority for matching (higher = more important)")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-priority', '-updated_at']

    def __str__(self):
        return f"{self.knowledge_type}: {self.question[:50]}..."


class ChatbotAnalytics(models.Model):
    """Analytics for chatbot usage"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='analytics')
    total_messages = models.IntegerField(default=0)
    user_messages = models.IntegerField(default=0)
    bot_messages = models.IntegerField(default=0)
    session_duration = models.DurationField(null=True, blank=True)
    user_satisfaction = models.IntegerField(
        null=True, 
        blank=True, 
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Analytics for Session {self.session.id}"
