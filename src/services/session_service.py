"""
Session State Service for managing Streamlit session state
Following Single Responsibility Principle
"""

import logging
from typing import List, Optional
import streamlit as st
from .llm_service import LLMService
from .chat_service import ChatService

logger = logging.getLogger(__name__)

class SessionStateService:
    """Service for managing Streamlit session state"""
    
    def __init__(self):
        self.llm_service = LLMService()
        self.chat_service = ChatService()
        self._initialize_session_state()
    
    def _initialize_session_state(self):
        """Initialize all session state variables with proper defaults"""
        if "messages" not in st.session_state:
            st.session_state.messages = []
        
        if "current_chat_id" not in st.session_state:
            st.session_state.current_chat_id = None
    
    def get_messages(self) -> List[tuple]:
        """Get current chat messages"""
        return st.session_state.messages
    
    def set_messages(self, messages: List[tuple]):
        """Set current chat messages"""
        st.session_state.messages = messages
    
    def add_message(self, role: str, content: str):
        """Add a message to the current chat"""
        st.session_state.messages.append((role, content))
    
    def get_current_chat_id(self) -> Optional[str]:
        """Get current chat ID"""
        return st.session_state.current_chat_id
    
    def set_current_chat_id(self, chat_id: str):
        """Set current chat ID"""
        st.session_state.current_chat_id = chat_id
    
    def clear_messages(self):
        """Clear current messages"""
        st.session_state.messages = []
    
    def get_llm_service(self) -> LLMService:
        """Get LLM service instance"""
        return self.llm_service
    
    def get_chat_service(self) -> ChatService:
        """Get chat service instance"""
        return self.chat_service
    
    def is_llm_initialized(self) -> bool:
        """Check if LLM is properly initialized"""
        return self.llm_service.is_initialized()
