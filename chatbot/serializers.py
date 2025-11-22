from rest_framework import serializers
from .models import ChatSession, ChatMessage, ChatbotKnowledge, ChatbotAnalytics
from crash_reports.serializers import CrashReportSerializer


class ChatMessageSerializer(serializers.ModelSerializer):
    """Serializer for chat messages"""
    class Meta:
        model = ChatMessage
        fields = [
            'id', 'message_type', 'content', 'timestamp', 
            'related_crash_report', 'confidence_score', 'suggested_actions'
        ]
        read_only_fields = ['id', 'timestamp']


class ChatSessionSerializer(serializers.ModelSerializer):
    """Serializer for chat sessions"""
    messages = ChatMessageSerializer(many=True, read_only=True)
    user = serializers.StringRelatedField()
    
    class Meta:
        model = ChatSession
        fields = ['id', 'user', 'title', 'created_at', 'updated_at', 'is_active', 'messages']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ChatbotKnowledgeSerializer(serializers.ModelSerializer):
    """Serializer for chatbot knowledge base"""
    class Meta:
        model = ChatbotKnowledge
        fields = [
            'id', 'knowledge_type', 'question', 'answer', 'keywords',
            'related_model', 'priority', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ChatbotAnalyticsSerializer(serializers.ModelSerializer):
    """Serializer for chatbot analytics"""
    session = serializers.StringRelatedField()
    
    class Meta:
        model = ChatbotAnalytics
        fields = [
            'id', 'session', 'total_messages', 'user_messages', 'bot_messages',
            'session_duration', 'user_satisfaction', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ChatRequestSerializer(serializers.Serializer):
    """Serializer for chat requests"""
    message = serializers.CharField(max_length=1000)
    session_id = serializers.UUIDField(required=False, allow_null=True)
    context = serializers.JSONField(required=False, default=dict)


class ChatResponseSerializer(serializers.Serializer):
    """Serializer for chat responses"""
    response = serializers.CharField()
    session_id = serializers.UUIDField()
    confidence_score = serializers.FloatField()
    suggested_actions = serializers.ListField(child=serializers.CharField(), required=False)
    related_crash_report = CrashReportSerializer(required=False)
