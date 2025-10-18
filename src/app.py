"""
Simple Streamlit Chatbot with Google Gemini and Redis Chat History
Features:
- Simple chat interface
- Google Gemini integration
- Redis-based chat history persistence
- Session management with TTL
- Clean UI
- Modular architecture following SOLID principles
"""

import logging
from .controllers.chat_controller import ChatController
from .components.ui_components import UIComponents

# Configure logging
logging.basicConfig(level=logging.INFO)

def main():
    """Main application function"""
    # Setup UI
    UIComponents.setup_page_config()
    UIComponents.setup_custom_css()
    
    # Initialize chat controller
    chat_controller = ChatController()
    
    # Ensure initial chat exists
    chat_controller.ensure_initial_chat()
    
    # Render the application
    chat_controller.render_sidebar()
    chat_controller.render_main_interface()

if __name__ == "__main__":
    main()