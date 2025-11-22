from django.shortcuts import render
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from .models import ChatSession, ChatMessage, ChatbotKnowledge, ChatbotAnalytics
from .serializers import (
    ChatSessionSerializer, ChatMessageSerializer, ChatbotKnowledgeSerializer,
    ChatbotAnalyticsSerializer, ChatRequestSerializer, ChatResponseSerializer
)
from .services import ChatbotService
from django.db import models


class ChatbotViewSet(viewsets.ModelViewSet):
    """ViewSet for chatbot functionality"""
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        """Return queryset based on user role"""
        user = self.request.user
        if user.is_superuser:
            return ChatSession.objects.all()
        return ChatSession.objects.filter(user=user)
    
    def get_serializer_class(self):
        """Return appropriate serializer class"""
        if self.action == 'create':
            return ChatRequestSerializer
        return ChatSessionSerializer
    
    @action(detail=False, methods=['post'])
    def chat(self, request):
        """Process a chat message and return response"""
        import logging
        logger = logging.getLogger(__name__)
        
        logger.info(f"Received chat request: {request.data}")
        
        serializer = ChatRequestSerializer(data=request.data)
        if serializer.is_valid():
            message = serializer.validated_data['message']
            session_id = serializer.validated_data.get('session_id')
            context = serializer.validated_data.get('context', {})
            
            # Process message through chatbot service
            chatbot_service = ChatbotService()
            response_data = chatbot_service.process_message(
                user=request.user,
                message=message,
                session_id=session_id
            )
            
            # Add context to response
            response_data['context'] = context
            
            return Response(response_data, status=status.HTTP_200_OK)
        
        logger.error(f"Serializer validation failed: {serializer.errors}")
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def history(self, request):
        """Get user's chat history"""
        chatbot_service = ChatbotService()
        history = chatbot_service.get_user_chat_history(request.user)
        return Response(history, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'])
    def search(self, request):
        """Search knowledge base"""
        query = request.data.get('query', '')
        if not query:
            return Response(
                {'error': 'Query parameter is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        chatbot_service = ChatbotService()
        results = chatbot_service.search_knowledge_base(query)
        return Response(results, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['get'])
    def messages(self, request, pk=None):
        """Get messages for a specific chat session"""
        session = self.get_object()
        messages = session.messages.all().order_by('timestamp')
        serializer = ChatMessageSerializer(messages, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    @action(detail=True, methods=['post'])
    def rate_response(self, request, pk=None):
        """Rate the bot's response quality"""
        session = self.get_object()
        rating = request.data.get('rating')
        
        if not rating or not isinstance(rating, int) or rating < 1 or rating > 5:
            return Response(
                {'error': 'Rating must be an integer between 1 and 5'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        analytics, created = ChatbotAnalytics.objects.get_or_create(session=session)
        analytics.user_satisfaction = rating
        analytics.save()
        
        return Response({'message': 'Rating saved successfully'}, status=status.HTTP_200_OK)


class ChatbotKnowledgeViewSet(viewsets.ModelViewSet):
    """ViewSet for managing chatbot knowledge base"""
    queryset = ChatbotKnowledge.objects.all()
    serializer_class = ChatbotKnowledgeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Filter by knowledge type if specified"""
        queryset = ChatbotKnowledge.objects.all()
        knowledge_type = self.request.query_params.get('type', None)
        if knowledge_type:
            queryset = queryset.filter(knowledge_type=knowledge_type)
        return queryset.filter(is_active=True)
    
    @action(detail=False, methods=['post'])
    def bulk_create(self, request):
        """Create multiple knowledge entries at once"""
        entries = request.data.get('entries', [])
        if not entries:
            return Response(
                {'error': 'Entries list is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        created_entries = []
        for entry_data in entries:
            serializer = self.get_serializer(data=entry_data)
            if serializer.is_valid():
                entry = serializer.save()
                created_entries.append(serializer.data)
            else:
                return Response(
                    {'error': f'Invalid entry: {serializer.errors}'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(created_entries, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['post'])
    def toggle_status(self, request, pk=None):
        """Toggle the active status of a knowledge entry"""
        entry = self.get_object()
        entry.is_active = not entry.is_active
        entry.save()
        
        return Response({
            'id': entry.id,
            'is_active': entry.is_active,
            'message': f"Entry {'activated' if entry.is_active else 'deactivated'}"
        }, status=status.HTTP_200_OK)


class ChatbotAnalyticsViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for chatbot analytics (read-only)"""
    serializer_class = ChatbotAnalyticsSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Return analytics based on user role"""
        user = self.request.user
        if user.is_superuser:
            return ChatbotAnalytics.objects.all()
        return ChatbotAnalytics.objects.filter(session__user=user)
    
    @action(detail=False, methods=['get'])
    def summary(self, request):
        """Get summary analytics"""
        user = request.user
        queryset = self.get_queryset()
        
        total_sessions = queryset.count()
        total_messages = sum(analytics.total_messages for analytics in queryset)
        avg_satisfaction = queryset.filter(user_satisfaction__isnull=False).aggregate(
            avg=models.Avg('user_satisfaction')
        )['avg'] or 0
        
        # Get recent activity
        recent_sessions = queryset.order_by('-created_at')[:5]
        
        summary = {
            'total_sessions': total_sessions,
            'total_messages': total_messages,
            'average_satisfaction': round(avg_satisfaction, 2),
            'recent_sessions': ChatbotAnalyticsSerializer(recent_sessions, many=True).data
        }
        
        return Response(summary, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def trends(self, request):
        """Get analytics trends over time"""
        from django.db.models import Count, Avg
        from django.utils import timezone
        from datetime import timedelta
        
        # Get data for last 30 days
        end_date = timezone.now()
        start_date = end_date - timedelta(days=30)
        
        queryset = self.get_queryset().filter(created_at__range=[start_date, end_date])
        
        # Daily trends
        daily_data = queryset.extra(
            select={'day': 'date(created_at)'}
        ).values('day').annotate(
            sessions=Count('id'),
            messages=Avg('total_messages'),
            satisfaction=Avg('user_satisfaction')
        ).order_by('day')
        
        return Response({
            'period': 'last_30_days',
            'daily_trends': daily_data
        }, status=status.HTTP_200_OK)


class ChatbotAdminView(APIView):
    """Admin view for chatbot management"""
    permission_classes = [permissions.IsAdminUser]
    
    def get(self, request):
        """Get chatbot system overview"""
        total_sessions = ChatSession.objects.count()
        total_messages = ChatMessage.objects.count()
        total_knowledge = ChatbotKnowledge.objects.count()
        active_knowledge = ChatbotKnowledge.objects.filter(is_active=True).count()
        
        # User engagement
        active_users = User.objects.filter(chat_sessions__isnull=False).distinct().count()
        
        overview = {
            'total_sessions': total_sessions,
            'total_messages': total_messages,
            'total_knowledge': total_knowledge,
            'active_knowledge': active_knowledge,
            'active_users': active_users,
            'system_health': 'Good' if active_knowledge > 0 else 'Needs Setup'
        }
        
        return Response(overview, status=status.HTTP_200_OK)
    
    def post(self, request):
        """Initialize default knowledge base"""
        from .management.commands import setup_default_knowledge
        
        try:
            setup_default_knowledge()
            return Response({
                'message': 'Default knowledge base initialized successfully'
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({
                'error': f'Failed to initialize knowledge base: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
