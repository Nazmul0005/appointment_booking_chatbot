# config.py - Configuration settings for the medical chatbot
import os

class Config:
    """Configuration class for the medical chatbot"""
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', 'your-openai-api-key-here')
    OPENAI_MODEL = "gpt-3.5-turbo"
    MAX_TOKENS = 300
    TEMPERATURE = 0.7
    
    # Database Configuration
    DATABASE_NAME = "medical_chatbot.db"
    
    # Conversation Settings
    MAX_HISTORY_LENGTH = 10
    
    # Application Settings
    APP_NAME = "Medical Chatbot"
    APP_VERSION = "1.0.0"
    
    # Medical Specialties
    MEDICAL_SPECIALTIES = [
        'General Medicine',
        'Cardiology', 
        'Dermatology',
        'Pediatrics',
        'Orthopedics',
        'Neurology',
        'Psychiatry',
        'Ophthalmology',
        'ENT',
        'Gynecology'
    ]
    
    # Time slots for appointments
    APPOINTMENT_SLOTS = [
        '09:00', '09:30', '10:00', '10:30', '11:00', '11:30',
        '12:00', '12:30', '14:00', '14:30', '15:00', '15:30',
        '16:00', '16:30', '17:00', '17:30'
    ]
    
    # Days of the week
    AVAILABLE_DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
    
    @classmethod
    def get_welcome_message(cls):
        """Get welcome message"""
        return f"""
🏥 **{cls.APP_NAME} v{cls.APP_VERSION}**
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Hello! I'm here to help with your health questions and medical needs.

**What I can do:**
• 💬 Answer general health questions  
• 👨‍⚕️ Show available doctors and specialists
• 📅 Help you book medical appointments
• 📋 Check your appointment status
• 🏥 Provide hospital information

**Quick Commands:**
• Type "help" for detailed instructions
• Type "show doctors" to see available physicians
• Type "book appointment" to schedule a visit

⚠️ **Important:** This chatbot provides information only and is not a substitute for professional medical advice, diagnosis, or treatment.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        """
    
    @classmethod
    def validate_config(cls):
        """Validate configuration settings"""
        if cls.OPENAI_API_KEY == 'your-openai-api-key-here':
            print("⚠️ Warning: Please set your OpenAI API key in config.py or as environment variable")
            return False
        return True