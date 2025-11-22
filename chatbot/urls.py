from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ChatbotViewSet, ChatbotKnowledgeViewSet, ChatbotAnalyticsViewSet, ChatbotAdminView
)

router = DefaultRouter()
router.register(r'chat', ChatbotViewSet, basename='chatbot')
router.register(r'knowledge', ChatbotKnowledgeViewSet, basename='knowledge')
router.register(r'analytics', ChatbotAnalyticsViewSet, basename='analytics')

urlpatterns = [
    path('', include(router.urls)),
    path('admin/', ChatbotAdminView.as_view(), name='chatbot-admin'),
]
