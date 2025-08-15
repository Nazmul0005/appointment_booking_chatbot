# chatbot.py - Main chatbot class that orchestrates all modules
from database_manager import DatabaseManager
from ai_handler import AIHandler
from intent_detector import IntentDetector
from dotenv import load_dotenv
import os
from datetime import datetime

class MedicalChatbot:
    """Main medical chatbot class that orchestrates all functionality"""
    
    def __init__(self):
        # Load environment variables
        load_dotenv()
        api_key = os.getenv('OPENAI_API_KEY')
        
        if not api_key:
            raise ValueError("OpenAI API key not found. Please check your .env file.")
        
        # Initialize all modules
        self.db_manager = DatabaseManager()
        self.ai_handler = AIHandler(api_key)
        self.intent_detector = IntentDetector()
        
        # Chatbot state
        self.current_context = None
        self.user_data = {}
    
    def get_response(self, user_message):
        """Main response handler - routes to appropriate module"""
        try:
            # Check if we're in the middle of a booking
            if self.current_context and self.current_context.get('action') == 'booking':
                return self._handle_book_appointment(user_message)
            
            # Detect user intent
            intent = self.intent_detector.detect_intent(user_message)
            
            # Handle database-related intents
            if intent == 'list_doctors':
                return self._handle_list_doctors(user_message)
            
            elif intent == 'book_appointment':
                # Changed this line to pass user_message
                return self._handle_book_appointment(user_message)
            
            elif intent == 'check_appointments':
                return self._handle_check_appointments()
            
            elif intent == 'cancel_appointment':
                return self._handle_cancel_appointment()
            
            # Handle help requests
            elif 'help' in user_message.lower():
                return self.intent_detector.get_help_message()
            
            # Default to AI conversation
            else:
                return self.ai_handler.get_ai_response(user_message)
                
        except Exception as e:
            return f"❌ Sorry, I encountered an error: {str(e)}"
    
    def _handle_list_doctors(self, user_message):
        """Handle doctor listing requests"""
        # Check if user specified a specialty
        specialty = self._extract_specialty(user_message)
        doctors = self.db_manager.get_doctors_list(specialty)
        return self.intent_detector.format_doctors_list(doctors)
    
    def _handle_book_appointment(self, user_message):
        """Handle appointment booking requests"""
        if not self.current_context or self.current_context.get('action') != 'booking':
            # Start booking process
            self.current_context = {
                'action': 'booking',
                'step': 'doctor_id',
                'data': {}
            }
            doctors = self.db_manager.get_doctors_list()
            return self.intent_detector.format_doctors_list(doctors) + "\n\n🔄 Please enter the Doctor ID:"
        
        # Handle each booking step
        step = self.current_context.get('step')
        data = self.current_context.get('data', {})
        
        if step == 'doctor_id':
            try:
                doctor_id = int(user_message)
                doctor = self.db_manager.get_doctor_by_id(doctor_id)
                if not doctor:
                    return "❌ Invalid Doctor ID. Please try again:"
                data['doctor_id'] = doctor_id
                self.current_context['step'] = 'full_name'
                return "👤 Please enter your full name:"
            except ValueError:
                return "❌ Please enter a valid Doctor ID number:"
        
        elif step == 'full_name':
            if len(user_message.split()) < 2:
                return "❌ Please enter your full name (first and last name):"
            data['full_name'] = user_message
            self.current_context['step'] = 'phone'
            return "📞 Please enter your phone number:"
        
        elif step == 'phone':
            if not user_message.replace('+', '').isdigit():
                return "❌ Please enter a valid phone number:"
            data['phone'] = user_message
            self.current_context['step'] = 'date'
            return "📅 Please enter your preferred date (YYYY-MM-DD):"
        
        elif step == 'date':
            try:
                date = datetime.strptime(user_message, '%Y-%m-%d')
                if date.date() < datetime.now().date():
                    return "❌ Cannot book appointments in the past. Please enter a future date:"
                data['date'] = user_message
                self.current_context['step'] = 'time'
                return "⏰ Please enter your preferred time (HH:MM):"
            except ValueError:
                return "❌ Invalid date format. Please use YYYY-MM-DD:"
        
        elif step == 'time':
            try:
                # Convert 12-hour format to 24-hour if needed
                time_input = user_message.upper().strip()
                if 'AM' in time_input or 'PM' in time_input:
                    try:
                        time_obj = datetime.strptime(time_input, '%I %p')
                        data['time'] = time_obj.strftime('%H:%M')
                    except ValueError:
                        return "❌ Invalid time format. Please use HH:MM (24-hour format) or HH AM/PM:"
                else:
                    # Validate 24-hour format
                    time_obj = datetime.strptime(time_input, '%H:%M')
                    data['time'] = time_input

                # Process complete booking
                success, message = self.process_booking_data(
                    data['full_name'],
                    data['phone'],
                    data['doctor_id'],
                    data['date'],
                    data['time']
                )
                
                # Reset context
                self.current_context = None
                return message
                
            except ValueError:
                return "❌ Invalid time format. Please use HH:MM (24-hour format) or HH AM/PM:"
        
        return "❌ Something went wrong. Please try booking again."
    
    def _handle_check_appointments(self):
        """Handle appointment checking requests"""
        return "📞 Please provide your phone number to check your appointments."
    
    def _handle_cancel_appointment(self):
        """Handle appointment cancellation requests"""
        return "📞 To cancel an appointment, please provide your phone number and appointment ID."
    
    def _extract_specialty(self, message):
        """Extract medical specialty from user message"""
        specialties = ['cardiology', 'dermatology', 'pediatrics', 'orthopedics', 'general medicine']
        message_lower = message.lower()
        
        for specialty in specialties:
            if specialty in message_lower:
                return specialty
        return None
    
    def process_booking_data(self, patient_name, patient_phone, doctor_id, date, time):
        """Process appointment booking with validation"""
        try:
            # Input validation
            if not all([patient_name, patient_phone, doctor_id, date, time]):
                return False, "❌ All fields are required."

            # Validate doctor exists
            doctor = self.db_manager.get_doctor_by_id(doctor_id)
            if not doctor:
                return False, "❌ Doctor not found. Please check the doctor ID."
            
            # Validate date format (YYYY-MM-DD)
            try:
                booking_date = datetime.strptime(date, '%Y-%m-%d')
                if booking_date.date() < datetime.now().date():
                    return False, "❌ Cannot book appointments in the past."
            except ValueError:
                return False, "❌ Invalid date format. Please use YYYY-MM-DD."

            # Validate time format (HH:MM)
            try:
                datetime.strptime(time, '%H:%M')
            except ValueError:
                return False, "❌ Invalid time format. Please use HH:MM (24-hour format)."

            # Book appointment
            success, message = self.db_manager.book_appointment(
                patient_name, patient_phone, doctor_id, date, time
            )
            
            if success:
                return True, (
                    f"✅ Appointment confirmed!\n"
                    f"👨‍⚕️ Doctor: {doctor[1]}\n"
                    f"👤 Patient: {patient_name}\n"
                    f"📞 Phone: {patient_phone}\n"
                    f"📅 Date: {date}\n"
                    f"⏰ Time: {time}"
                )
            else:
                return False, f"❌ {message}"
                
        except Exception as e:
            return False, f"❌ Error processing booking: {str(e)}"
    
    def check_user_appointments(self, phone_number):
        """Check appointments for a user"""
        appointments = self.db_manager.get_patient_appointments(phone_number)
        return self.intent_detector.format_appointments_list(appointments)
    
    def cancel_user_appointment(self, appointment_id, phone_number):
        """Cancel user appointment"""
        success, message = self.db_manager.cancel_appointment(appointment_id, phone_number)
        return "✅ " + message if success else "❌ " + message
    
    def start_chat(self):
        """Main chat loop"""
        print("🏥 **Medical Chatbot** - Hello! I'm here to help with your health questions.")
        print("💡 I can answer medical questions and help with hospital services.")
        print("🩺 Try: 'show doctors', 'book appointment', 'help', or ask any health question")
        print("⚠️  Remember: I'm not a replacement for professional medical advice.\n")
        
        while True:
            try:
                user_input = input("You: ").strip()
                
                # Exit commands
                if user_input.lower() in ['quit', 'exit', 'bye', 'goodbye']:
                    print("Chatbot: Thank you for using our medical assistant. Stay healthy! 👋")
                    break
                
                if not user_input:
                    continue
                
                # Get and display response
                print("\nChatbot:")
                response = self.get_response(user_input)
                print(response)
                print("-" * 50)
                
            except KeyboardInterrupt:
                print("\n\nChatbot: Goodbye! Take care of your health! 👋")
                break
            except Exception as e:
                print(f"❌ An error occurred: {e}")
    
    def get_stats(self):
        """Get chatbot statistics"""
        doctors = self.db_manager.get_doctors_list()
        return {
            'total_doctors': len(doctors),
            'conversation_length': self.ai_handler.get_history_length(),
            'database_status': 'Connected' if doctors else 'Error'
        }