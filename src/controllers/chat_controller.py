"""
Chat Controller for handling chat operations
Following Single Responsibility Principle
"""

import logging
import streamlit as st
from typing import List, Dict, Any
from ..services.session_service import SessionStateService
from ..services.chat_service import ChatService
from ..services.llm_service import LLMService
from ..components.ui_components import UIComponents

logger = logging.getLogger(__name__)

class ChatController:
    """Controller for handling chat operations"""
    
    def __init__(self):
        self.session_service = SessionStateService()
        self.chat_service = self.session_service.get_chat_service()
        self.llm_service = self.session_service.get_llm_service()
        self.ui_components = UIComponents()
    
    def handle_new_chat(self):
        """Handle creating a new chat"""
        try:
            # Save current chat if it has messages
            if self.session_service.get_messages():
                self.save_current_chat()
            
            # Create new chat
            new_chat_id = self.chat_service.create_new_chat()
            self.session_service.set_current_chat_id(new_chat_id)
            self.session_service.clear_messages()
            
            st.rerun()
        except Exception as e:
            logger.error(f"Failed to create new chat: {str(e)}")
            st.error(f"Failed to create new chat: {str(e)}")
    
    def handle_load_chat(self, chat_id: str):
        """Handle loading a chat session"""
        try:
            # Save current chat before switching
            if self.session_service.get_messages():
                self.save_current_chat()
            
            # Load the selected chat
            session_data = self.chat_service.load_chat(chat_id)
            if session_data:
                self.session_service.set_current_chat_id(chat_id)
                self.session_service.set_messages(session_data.get("messages", []))
                st.rerun()
            else:
                st.error(f"Chat session {chat_id} not found")
        except Exception as e:
            logger.error(f"Failed to load chat {chat_id}: {str(e)}")
            st.error(f"Failed to load chat session {chat_id}")
    
    def handle_delete_chat(self, chat_id: str):
        """Handle deleting a chat session"""
        try:
            success = self.chat_service.delete_chat(chat_id)
            if success:
                # If we're deleting the current chat, create a new one
                if self.session_service.get_current_chat_id() == chat_id:
                    self.handle_new_chat()
                else:
                    st.rerun()
            else:
                st.error(f"Failed to delete chat session {chat_id}")
        except Exception as e:
            logger.error(f"Failed to delete chat {chat_id}: {str(e)}")
            st.error(f"Failed to delete chat session {chat_id}")
    
    def handle_user_input(self, user_input: str):
        """Handle user input and generate response"""
        try:
            # Display user message
            with st.chat_message("user"):
                st.markdown(user_input)
            
            # Add user message to session state
            self.session_service.add_message("user", user_input)
            
            # Generate and display assistant response
            with st.spinner("Generating response..."):
                # Create config for agent (if using MCP tools)
                config = {"configurable": {"thread_id": self.session_service.get_current_chat_id() or "default"}}
                
                assistant_response = self.llm_service.generate_response(
                    self.session_service.get_messages(), 
                    user_input,
                    config=config
                )
            
            # Display assistant response
            with st.chat_message("assistant"):
                st.markdown(assistant_response)
            
            # Add assistant response to session state
            self.session_service.add_message("assistant", assistant_response)
            
            # Auto-save the chat after each interaction
            self.save_current_chat()
            
        except Exception as e:
            logger.error(f"Error handling user input: {str(e)}")
            st.error(f"Error processing your request: {str(e)}")
    
    def save_current_chat(self):
        """Save the current chat session"""
        chat_id = self.session_service.get_current_chat_id()
        messages = self.session_service.get_messages()
        
        if chat_id and messages:
            self.chat_service.save_chat(chat_id, messages)
    
    def get_chat_sessions(self) -> List[Dict[str, Any]]:
        """Get list of chat sessions"""
        return self.chat_service.list_chats()
    
    def get_current_chat_title(self) -> str:
        """Get current chat title"""
        chat_id = self.session_service.get_current_chat_id()
        if chat_id:
            return self.chat_service.get_chat_title(chat_id)
        return "New Chat"
    
    def ensure_initial_chat(self):
        """Ensure there's an initial chat session"""
        if not self.session_service.get_current_chat_id():
            self.handle_new_chat()
    
    def render_sidebar(self):
        """Render the sidebar with chat history"""
        current_chat_id = self.session_service.get_current_chat_id()
        sessions = self.get_chat_sessions()
        mcp_status = self.session_service.get_mcp_status()
        
        self.ui_components.render_sidebar(
            current_chat_id=current_chat_id,
            sessions=sessions,
            on_new_chat=self.handle_new_chat,
            on_load_chat=self.handle_load_chat,
            on_delete_chat=self.handle_delete_chat,
            mcp_status=mcp_status
        )
    
    def render_main_interface(self):
        """Render the main chat interface"""
        current_chat_id = self.session_service.get_current_chat_id()
        current_title = self.get_current_chat_title()
        messages = self.session_service.get_messages()
        
        self.ui_components.render_main_interface(
            current_chat_id=current_chat_id,
            current_title=current_title,
            messages=messages,
            on_user_input=self.handle_user_input
        )
