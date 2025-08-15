# ai_handler.py - Handles OpenAI API interactions
from openai import OpenAI

class AIHandler:
    """Handles AI conversation using OpenAI's API"""
    
    def __init__(self, api_key):
        self.client = OpenAI(api_key=api_key)
        self.conversation_history = []
    
    def get_ai_response(self, user_message):
        """Get AI response using OpenAI's API"""
        try:
            # Add user message to history
            self.conversation_history.append({"role": "user", "content": user_message})
            
            # Get AI completion
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=self.conversation_history
            )
            
            # Extract and save AI response
            ai_response = response.choices[0].message.content
            self.conversation_history.append({"role": "assistant", "content": ai_response})
            
            return ai_response
            
        except Exception as e:
            return f"Error with AI response: {str(e)}"
    
    def get_history_length(self):
        """Get conversation history length"""
        return len(self.conversation_history)
    
    def handle_health_question(self, question):
        """Handle general health related questions"""
        try:
            system_prompt = """You are a medical assistant chatbot. Provide helpful but general medical 
            information. Always advise consulting a doctor for specific medical advice. Keep responses 
            professional and factual."""
            
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question}
            ]
            
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Error processing health question: {str(e)}"