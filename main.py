# main.py - Entry point for the medical chatbot application
from chatbot import MedicalChatbot

def main():
    """Main function to run the medical chatbot"""
    try:
        # Initialize and start the chatbot
        chatbot = MedicalChatbot()
        chatbot.start_chat()
    except Exception as e:
        print(f"Failed to start chatbot: {e}")

if __name__ == "__main__":
    main()