import re
import json
from typing import Dict, List, Tuple, Optional
from django.db.models import Q
from django.contrib.auth.models import User
from .models import ChatSession, ChatMessage, ChatbotKnowledge, ChatbotAnalytics
from crash_reports.models import CrashReport
from datetime import datetime, timedelta


class ChatbotService:
    """Service class for chatbot functionality"""
    
    def __init__(self):
        self.knowledge_base = self._load_knowledge_base()
    
    def _load_knowledge_base(self) -> Dict:
        """Load and cache the knowledge base"""
        knowledge = {}
        for kb in ChatbotKnowledge.objects.filter(is_active=True).order_by('-priority'):
            if kb.knowledge_type not in knowledge:
                knowledge[kb.knowledge_type] = []
            knowledge[kb.knowledge_type].append({
                'question': kb.question.lower(),
                'answer': kb.answer,
                'keywords': kb.keywords,
                'related_model': kb.related_model,
                'priority': kb.priority
            })
        return knowledge
    
    def process_message(self, user: User, message: str, session_id: Optional[str] = None) -> Dict:
        """Process a user message and generate a response"""
        
        try:
            # Get or create chat session
            session_user = user if user and user.is_authenticated else None
            session = self._get_or_create_session(session_user, session_id)
            
            # Save user message
            user_message = ChatMessage.objects.create(
                session=session,
                message_type='USER',
                content=message
            )
            
            # Generate bot response
            response_data = self._generate_response(message, user, session)
            
            # Save bot response
            bot_message = ChatMessage.objects.create(
                session=session,
                message_type='BOT',
                content=response_data['response'],
                confidence_score=response_data.get('confidence_score', 0.0),
                suggested_actions=response_data.get('suggested_actions', []),
                related_crash_report=response_data.get('related_crash_report')
            )
            
            # Update session
            session.updated_at = datetime.now()
            session.save()
            
            # Update analytics
            self._update_analytics(session)
            
            return {
                'response': response_data['response'],
                'session_id': str(session.id),
                'confidence_score': response_data.get('confidence_score', 0.0),
                'suggested_actions': response_data.get('suggested_actions', []),
                'related_crash_report': response_data.get('related_crash_report')
            }
        except Exception as e:
            # Log the error and return a friendly message
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error processing chatbot message: {str(e)}")
            
            # Return a default response
            return {
                'response': "Hello! I'm your crash report assistant. I can help you with:\\n"
                           "• Creating and managing crash reports\\n"
                           "• Checking report status\\n"
                           "• Viewing statistics\\n"
                           "• Answering questions about the system\\n\\n"
                           "What would you like to know?",
                'session_id': session_id or '',
                'confidence_score': 0.5,
                'suggested_actions': ['Create new report', 'View reports', 'Check status', 'Get help']
            }

    
    def _get_or_create_session(self, user: Optional[User], session_id: Optional[str] = None) -> ChatSession:
        """Get existing session or create new one"""
        if session_id:
            try:
                session = ChatSession.objects.get(id=session_id, user=user, is_active=True)
                return session
            except ChatSession.DoesNotExist:
                pass
        
        # Create new session
        title = f"Chat Session {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        return ChatSession.objects.create(user=user, title=title)
    
    def _generate_response(self, message: str, user: User, session: ChatSession) -> Dict:
        """Generate intelligent response based on user message"""
        message_lower = message.lower()
        
        # Check for crash report specific queries
        crash_report_response = self._handle_crash_report_query(message_lower, user)
        if crash_report_response:
            return crash_report_response
        
        # Check knowledge base
        knowledge_response = self._find_knowledge_match(message_lower)
        if knowledge_response:
            return knowledge_response
        
        # Check for common patterns
        pattern_response = self._handle_common_patterns(message_lower, user)
        if pattern_response:
            return pattern_response
        
        # Default response
        return {
            'response': "I'm here to help you with the crash report system. You can ask me about:\n"
                       "• How to create or edit crash reports\n"
                       "• Field requirements and validation rules\n"
                       "• Report status and workflow\n"
                       "• Statistics and analytics\n"
                       "• User roles and permissions\n\n"
                       "What would you like to know?",
            'confidence_score': 0.3,
            'suggested_actions': ['Create new report', 'View reports', 'Check status', 'View statistics']
        }
    
    def _handle_crash_report_query(self, message: str, user: User) -> Optional[Dict]:
        """Handle queries related to crash reports"""
        
        # Check for report number queries
        report_match = re.search(r'report\s+(\w+)', message)
        if report_match:
            report_number = report_match.group(1)
            try:
                crash_report = CrashReport.objects.get(report_number=report_number)
                if self._can_access_report(user, crash_report):
                    return {
                        'response': f"I found crash report {report_number}:\n"
                                   f"• Date: {crash_report.date}\n"
                                   f"• Location: {crash_report.location_city}, {crash_report.location_road}\n"
                                   f"• Status: {crash_report.status}\n"
                                   f"• Priority: {crash_report.priority}\n"
                                   f"• Total Injuries: {crash_report.total_injuries}\n\n"
                                   f"What would you like to know about this report?",
                        'confidence_score': 0.9,
                        'related_crash_report': crash_report,
                        'suggested_actions': ['Edit report', 'View details', 'Change status', 'Add notes']
                    }
            except CrashReport.DoesNotExist:
                return {
                    'response': f"Sorry, I couldn't find crash report {report_number}. Please check the report number and try again.",
                    'confidence_score': 0.8,
                    'suggested_actions': ['Search reports', 'Create new report', 'View all reports']
                }
        
        # Check for status queries
        if any(word in message for word in ['status', 'pending', 'approved', 'rejected']):
            return self._handle_status_query(message, user)
        
        # Check for creation queries
        if any(word in message for word in ['create', 'new', 'add', 'start']):
            return self._handle_creation_query(message, user)
        
        return None
    
    def _can_access_report(self, user: Optional[User], crash_report: CrashReport) -> bool:
        """Check if user can access a specific crash report"""
        if not user or not user.is_authenticated:
            return False
            
        # Admin users can access all reports
        if user.is_superuser:
            return True
        
        # Users can access reports they created
        if crash_report.created_by == user:
            return True
        
        # Check user profile role-based access
        try:
            profile = user.userprofile
            if profile.role == 'ADMIN':
                return True
            elif profile.role == 'SUPERVISOR':
                return True
            elif profile.role == 'POLICE_OFFICER':
                # Police officers can access reports in their jurisdiction
                return True
        except:
            pass
        
        return False
    
    def _handle_status_query(self, message: str, user: User) -> Dict:
        """Handle queries about report status"""
        if 'pending' in message or 'submitted' in message:
            count = CrashReport.objects.filter(status='SUBMITTED').count()
            return {
                'response': f"There are currently {count} crash reports pending review. "
                           f"You can view them in the 'Under Review' section.",
                'confidence_score': 0.8,
                'suggested_actions': ['View pending reports', 'Review reports', 'Dashboard']
            }
        elif 'approved' in message:
            count = CrashReport.objects.filter(status='APPROVED').count()
            return {
                'response': f"There are {count} approved crash reports in the system.",
                'confidence_score': 0.8,
                'suggested_actions': ['View approved reports', 'Export reports', 'Statistics']
            }
        elif 'rejected' in message:
            count = CrashReport.objects.filter(status='REJECTED').count()
            return {
                'response': f"There are {count} rejected crash reports. These need to be corrected and resubmitted.",
                'confidence_score': 0.8,
                'suggested_actions': ['View rejected reports', 'Correct reports', 'Resubmit']
            }
        
        return {
            'response': "I can help you check the status of crash reports. What would you like to know?",
            'confidence_score': 0.6,
            'suggested_actions': ['Check status', 'View all reports', 'Dashboard']
        }
    
    def _handle_creation_query(self, message: str, user: User) -> Dict:
        """Handle queries about creating new reports"""
        return {
            'response': "To create a new crash report:\n\n"
                       "1. Go to the 'Create Report' section\n"
                       "2. Fill in the required fields:\n"
                       "   • Date and time of the crash\n"
                       "   • Location details (city, road, landmarks)\n"
                       "   • Vehicle information for all involved vehicles\n"
                       "   • Driver details and conditions\n"
                       "   • Injury counts and severity\n"
                       "   • Environmental and roadway conditions\n"
                       "3. Add any relevant photos or diagrams\n"
                       "4. Review and submit\n\n"
                       "Would you like me to explain any specific field requirements?",
            'confidence_score': 0.9,
            'suggested_actions': ['Start new report', 'Field requirements', 'Validation rules', 'Examples']
        }
    
    def _find_knowledge_match(self, message: str) -> Optional[Dict]:
        """Find matching knowledge base entry"""
        best_match = None
        best_score = 0
        
        for knowledge_type, entries in self.knowledge_base.items():
            for entry in entries:
                score = self._calculate_match_score(message, entry)
                if score > best_score and score > 0.5:
                    best_score = score
                    best_match = entry
        
        if best_match:
            return {
                'response': best_match['answer'],
                'confidence_score': best_score,
                'suggested_actions': ['Ask follow-up', 'Related topics', 'Examples']
            }
        
        return None
    
    def _calculate_match_score(self, message: str, knowledge_entry: Dict) -> float:
        """Calculate how well a message matches a knowledge entry"""
        score = 0.0
        
        # Check keyword matches
        for keyword in knowledge_entry['keywords']:
            if keyword.lower() in message:
                score += 0.3
        
        # Check question similarity
        question_words = set(knowledge_entry['question'].lower().split())
        message_words = set(message.split())
        common_words = question_words.intersection(message_words)
        
        if question_words:
            word_similarity = len(common_words) / len(question_words)
            score += word_similarity * 0.7
        
        return min(score, 1.0)
    
    def _handle_common_patterns(self, message: str, user: User) -> Optional[Dict]:
        """Handle common message patterns"""
        
        # Greetings
        if any(word in message for word in ['hello', 'hi', 'hey', 'good morning', 'good afternoon']):
            return {
                'response': f"Hello! I'm your crash report system assistant. How can I help you today?",
                'confidence_score': 0.9,
                'suggested_actions': ['Create report', 'View reports', 'Get help', 'Statistics']
            }
        
        # Help requests
        if any(word in message for word in ['help', 'assist', 'support']):
            return {
                'response': "I'm here to help! I can assist you with:\n\n"
                           "📋 **Crash Reports**: Create, edit, view, and manage reports\n"
                           "📊 **Statistics**: View crash statistics and analytics\n"
                           "👥 **User Management**: Handle user roles and permissions\n"
                           "📧 **Notifications**: Manage email notifications\n"
                           "🔍 **Search**: Find specific reports or information\n\n"
                           "What would you like to do?",
                'confidence_score': 0.9,
                'suggested_actions': ['Create report', 'View reports', 'Statistics', 'User management']
            }
        
        # Statistics queries
        if any(word in message for word in ['statistics', 'stats', 'analytics', 'dashboard']):
            return self._get_statistics_summary()
        
        return None
    
    def _get_statistics_summary(self) -> Dict:
        """Get a summary of crash report statistics"""
        total_reports = CrashReport.objects.count()
        pending_reports = CrashReport.objects.filter(status='SUBMITTED').count()
        approved_reports = CrashReport.objects.filter(status='APPROVED').count()
        rejected_reports = CrashReport.objects.filter(status='REJECTED').count()
        
        return {
            'response': f"Here's a summary of your crash report system:\n\n"
                       f"📊 **Total Reports**: {total_reports}\n"
                       f"⏳ **Pending Review**: {pending_reports}\n"
                       f"✅ **Approved**: {approved_reports}\n"
                       f"❌ **Rejected**: {rejected_reports}\n\n"
                       f"You can view detailed statistics in the dashboard.",
            'confidence_score': 0.9,
            'suggested_actions': ['View dashboard', 'Detailed stats', 'Export data', 'Create report']
        }
    
    def _update_analytics(self, session: ChatSession):
        """Update analytics for the chat session"""
        analytics, created = ChatbotAnalytics.objects.get_or_create(session=session)
        
        messages = session.messages.all()
        analytics.total_messages = messages.count()
        analytics.user_messages = messages.filter(message_type='USER').count()
        analytics.bot_messages = messages.filter(message_type='BOT').count()
        
        if analytics.total_messages > 1:
            first_message = messages.first()
            last_message = messages.last()
            duration = last_message.timestamp - first_message.timestamp
            analytics.session_duration = duration
        
        analytics.save()
    
    def get_user_chat_history(self, user: User, limit: int = 10) -> List[Dict]:
        """Get user's chat history"""
        sessions = ChatSession.objects.filter(user=user, is_active=True)[:limit]
        return [
            {
                'session_id': str(session.id),
                'title': session.title,
                'created_at': session.created_at,
                'message_count': session.messages.count()
            }
            for session in sessions
        ]
    
    def search_knowledge_base(self, query: str) -> List[Dict]:
        """Search the knowledge base"""
        results = []
        query_lower = query.lower()
        
        for knowledge_type, entries in self.knowledge_base.items():
            for entry in entries:
                if (query_lower in entry['question'].lower() or 
                    any(keyword.lower() in query_lower for keyword in entry['keywords'])):
                    results.append({
                        'type': knowledge_type,
                        'question': entry['question'],
                        'answer': entry['answer'],
                        'relevance_score': self._calculate_match_score(query_lower, entry)
                    })
        
        # Sort by relevance
        results.sort(key=lambda x: x['relevance_score'], reverse=True)
        return results[:5]  # Return top 5 results
