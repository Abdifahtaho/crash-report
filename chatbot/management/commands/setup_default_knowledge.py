from django.core.management.base import BaseCommand
from chatbot.models import ChatbotKnowledge


class Command(BaseCommand):
    help = 'Set up default knowledge base for the crash report chatbot'

    def handle(self, *args, **options):
        self.stdout.write('Setting up default knowledge base...')
        
        # Default knowledge entries
        knowledge_entries = [
            {
                'knowledge_type': 'FAQ',
                'question': 'How do I create a new crash report?',
                'answer': 'To create a new crash report:\n\n1. Navigate to the "Create Report" section\n2. Fill in all required fields including date, location, vehicle details, and driver information\n3. Add any relevant photos or diagrams\n4. Review the information and submit\n\nRequired fields are marked with an asterisk (*) and must be completed before submission.',
                'keywords': ['create', 'new', 'report', 'crash', 'accident', 'start'],
                'related_model': 'CrashReport',
                'priority': 10
            },
            {
                'knowledge_type': 'FAQ',
                'question': 'What information is required for a crash report?',
                'answer': 'Required information for a crash report includes:\n\n• Date and time of the crash\n• Location (city, road, landmarks)\n• Vehicle information for all involved vehicles\n• Driver details and license information\n• Injury counts and severity\n• Environmental conditions\n• Roadway conditions\n• Officer information and signature',
                'keywords': ['required', 'information', 'fields', 'mandatory', 'must have'],
                'related_model': 'CrashReport',
                'priority': 9
            },
            {
                'knowledge_type': 'PROCEDURE',
                'question': 'How do I submit a crash report for review?',
                'answer': 'To submit a crash report for review:\n\n1. Complete all required fields in the report\n2. Review the information for accuracy\n3. Click the "Submit for Review" button\n4. The report will be marked as "Submitted" status\n5. A supervisor or admin will review the report\n6. You will receive notifications about the review status',
                'keywords': ['submit', 'review', 'approval', 'workflow', 'process'],
                'related_model': 'CrashReport',
                'priority': 8
            },
            {
                'knowledge_type': 'PROCEDURE',
                'question': 'What happens after I submit a crash report?',
                'answer': 'After submitting a crash report:\n\n1. The report status changes to "Submitted"\n2. It appears in the supervisor\'s review queue\n3. A supervisor reviews the report for completeness and accuracy\n4. The report may be approved, rejected, or sent back for corrections\n5. You will receive email notifications about status changes\n6. If approved, the report becomes part of the official record',
                'keywords': ['after', 'submit', 'what happens', 'next steps', 'workflow'],
                'related_model': 'CrashReport',
                'priority': 8
            },
            {
                'knowledge_type': 'FIELD_INFO',
                'question': 'What are the valid collision types?',
                'answer': 'Valid collision types include:\n\n• Head-on collision\n• Rear-end collision\n• Side-impact collision\n• Rollover\n• Single vehicle collision\n• Multiple vehicle collision\n• Pedestrian collision\n• Bicycle collision\n• Animal collision\n• Fixed object collision\n\nYou can select multiple types if applicable to the crash.',
                'keywords': ['collision', 'type', 'accident', 'crash', 'impact'],
                'related_model': 'CrashReport',
                'priority': 7
            },
            {
                'knowledge_type': 'FIELD_INFO',
                'question': 'What environmental conditions should I record?',
                'answer': 'Environmental conditions to record include:\n\n• Weather conditions (rain, snow, fog, clear)\n• Visibility (day, night, dawn, dusk)\n• Road surface conditions (wet, dry, icy, snowy)\n• Lighting conditions (street lights, no lights, natural light)\n• Traffic control devices (traffic lights, stop signs, yield signs)\n• Road construction or maintenance activities',
                'keywords': ['environmental', 'weather', 'conditions', 'visibility', 'lighting'],
                'related_model': 'CrashReport',
                'priority': 7
            },
            {
                'knowledge_type': 'VALIDATION',
                'question': 'What are the age restrictions for drivers?',
                'answer': 'Driver age restrictions:\n\n• Minimum age: 16 years old\n• Maximum age: 120 years old\n• Drivers under 18 may have additional restrictions based on local laws\n• Commercial drivers may have different age requirements\n\nAge validation ensures data integrity and legal compliance.',
                'keywords': ['age', 'driver', 'restrictions', 'minimum', 'maximum', 'validation'],
                'related_model': 'CrashReport',
                'priority': 6
            },
            {
                'knowledge_type': 'VALIDATION',
                'question': 'How do I handle missing or unknown information?',
                'answer': 'For missing or unknown information:\n\n• Use "Unknown" or "N/A" for truly unknown values\n• Leave optional fields blank if not applicable\n• Required fields must have a value\n• If information becomes available later, you can edit the report before submission\n• Contact the reporting officer if critical information is missing',
                'keywords': ['missing', 'unknown', 'information', 'handle', 'deal with'],
                'related_model': 'CrashReport',
                'priority': 6
            },
            {
                'knowledge_type': 'GENERAL',
                'question': 'What are the different user roles in the system?',
                'answer': 'User roles in the crash report system:\n\n• **Police Officer**: Can create, edit, and view crash reports\n• **Insurance Agent**: Can view approved reports and manage notifications\n• **Administrator**: Full system access, user management, and system configuration\n• **Supervisor**: Can review, approve, and reject reports\n\nEach role has specific permissions and access levels.',
                'keywords': ['roles', 'permissions', 'access', 'user types', 'authority'],
                'related_model': 'UserProfile',
                'priority': 5
            },
            {
                'knowledge_type': 'GENERAL',
                'question': 'How do I view crash report statistics?',
                'answer': 'To view crash report statistics:\n\n1. Navigate to the Dashboard or Statistics section\n2. View summary statistics including total reports, pending reviews, and approvals\n3. Filter by date range, location, or other criteria\n4. Export data for analysis or reporting\n5. View trends and patterns over time\n\nStatistics are updated in real-time as reports are processed.',
                'keywords': ['statistics', 'stats', 'dashboard', 'analytics', 'reports', 'view'],
                'related_model': 'CrashStatistics',
                'priority': 5
            }
        ]
        
        created_count = 0
        updated_count = 0
        
        for entry_data in knowledge_entries:
            # Check if entry already exists
            existing_entry = ChatbotKnowledge.objects.filter(
                question=entry_data['question']
            ).first()
            
            if existing_entry:
                # Update existing entry
                for key, value in entry_data.items():
                    setattr(existing_entry, key, value)
                existing_entry.save()
                updated_count += 1
                self.stdout.write(f'Updated: {entry_data["question"][:50]}...')
            else:
                # Create new entry
                ChatbotKnowledge.objects.create(**entry_data)
                created_count += 1
                self.stdout.write(f'Created: {entry_data["question"][:50]}...')
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully set up knowledge base: {created_count} created, {updated_count} updated'
            )
        )
        
        # Verify setup
        total_entries = ChatbotKnowledge.objects.filter(is_active=True).count()
        self.stdout.write(f'Total active knowledge entries: {total_entries}')
        
        if total_entries == 0:
            self.stdout.write(
                self.style.WARNING(
                    'Warning: No active knowledge entries found. Please check the setup.'
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    'Knowledge base setup completed successfully!'
                )
            )
