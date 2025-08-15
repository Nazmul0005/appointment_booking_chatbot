# intent_detector.py - Handles user intent detection and response formatting
class IntentDetector:
    """Detects user intents and formats responses"""
    
    def __init__(self):
        self.intent_keywords = {
            'list_doctors': ['doctor', 'doctors', 'physician', 'specialist', 'list', 'show', 'available', 'find'],
            'book_appointment': ['book', 'appointment', 'schedule', 'reserve', 'appoint'],
            'check_appointments': ['my appointment', 'my booking', 'check appointment', 'view appointment', 'appointment status'],
            'cancel_appointment': ['cancel', 'cancel appointment', 'remove appointment', 'delete appointment']
        }
    
    def detect_intent(self, user_message):
        """Detect user intent from message"""
        message_lower = user_message.lower()
        
        # Check for doctor listing intent
        if self._has_keywords(message_lower, self.intent_keywords['list_doctors'][:4]) and \
           self._has_keywords(message_lower, self.intent_keywords['list_doctors'][4:]):
            return 'list_doctors'
        
        # Check for appointment booking
        if self._has_keywords(message_lower, self.intent_keywords['book_appointment']):
            return 'book_appointment'
        
        # Check for appointment checking
        if any(phrase in message_lower for phrase in self.intent_keywords['check_appointments']):
            return 'check_appointments'
        
        # Check for appointment cancellation
        if self._has_keywords(message_lower, self.intent_keywords['cancel_appointment']):
            return 'cancel_appointment'
        
        return 'general_chat'
    
    def _has_keywords(self, message, keywords):
        """Check if message contains any of the specified keywords"""
        return any(word in message for word in keywords)
    
    def format_doctors_list(self, doctors):
        """Format doctors list for display"""
        if not doctors:
            return "❌ No doctors found."
        
        response = "🏥 **Available Doctors:**\n\n"
        for doctor in doctors:
            response += f"🩺 **{doctor[1]}** (ID: {doctor[0]})\n"
            response += f"   📋 Specialty: {doctor[2]}\n"
            response += f"   ⏰ Experience: {doctor[3]} years\n"
            response += f"   📅 Available: {doctor[5]} ({doctor[6]})\n"
            response += f"   📞 Phone: {doctor[4]}\n\n"
        
        response += "📝 **To book an appointment, please provide:**\n"
        response += "• Doctor ID\n• Your full name\n• Your phone number\n• Preferred date (YYYY-MM-DD)\n• Preferred time (HH:MM)"
        return response
    
    def format_appointments_list(self, appointments):
        """Format appointments list for display"""
        if not appointments:
            return "📅 You have no scheduled appointments."
        
        response = "📅 **Your Scheduled Appointments:**\n\n"
        for apt in appointments:
            response += f"🏥 **Appointment #{apt[0]}**\n"
            response += f"   👨‍⚕️ Doctor: {apt[8]} ({apt[9]})\n"
            response += f"   📅 Date: {apt[4]}\n"
            response += f"   ⏰ Time: {apt[5]}\n"
            response += f"   📊 Status: {apt[6]}\n\n"
        
        return response
    
    def format_booking_prompt(self, doctors):
        """Format booking prompt with doctors list"""
        response = "📋 **I can help you book an appointment!**\n\n"
        response += "First, here are our available doctors:\n\n"
        response += self.format_doctors_list(doctors)
        return response
    
    def get_help_message(self):
        """Get help message with available commands"""
        return """
🤖 **Medical Chatbot Help**

**What I can do:**
• Answer general health questions
• Show available doctors: "show doctors" or "list doctors"
• Help book appointments: "book appointment"
• Check your appointments: "check my appointments"
• Cancel appointments: "cancel appointment"
• Provide medical information and guidance

**Commands you can try:**
• "show doctors"
• "book appointment" 
• "check my appointments"
• "What are the symptoms of flu?"
• "When should I see a doctor?"

⚠️ **Important:** I'm not a replacement for professional medical advice. For emergencies, call emergency services immediately.
        """