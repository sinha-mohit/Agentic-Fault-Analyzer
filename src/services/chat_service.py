"""
Chat Service for managing chat sessions
Following Single Responsibility Principle
"""

import uuid
import logging
from datetime import datetime
from typing import Dict, Any, List, Optional
from utils.redis_client import redis_manager

logger = logging.getLogger(__name__)

class ChatService:
    """Service for managing chat sessions"""
    
    def __init__(self):
        self.redis_manager = redis_manager
    
    def create_new_chat(self) -> str:
        """Create a new chat session"""
        # Generate new chat ID
        new_chat_id = str(uuid.uuid4())
        chat_title = f"Chat {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        logger.info(f"Creating new chat session: {chat_title}")
        
        # Store session in Redis
        try:
            self.redis_manager.create_session(new_chat_id, chat_title)
            logger.info(f"Session {new_chat_id} created successfully")
            return new_chat_id
        except Exception as e:
            logger.error(f"Failed to create session in Redis: {str(e)}")
            raise Exception(f"Failed to create session: {str(e)}")
    
    def save_chat(self, chat_id: str, messages: List[tuple]) -> bool:
        """Save the current chat session"""
        if not chat_id or not messages:
            return False
            
        try:
            self.redis_manager.save_session(chat_id, messages)
            logger.info(f"Session {chat_id} saved successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to save session to Redis: {str(e)}")
            return False
    
    def load_chat(self, chat_id: str) -> Optional[Dict[str, Any]]:
        """Load a specific chat session"""
        try:
            logger.info(f"Loading chat session: {chat_id}")
            session_data = self.redis_manager.load_session(chat_id)
            
            if session_data:
                return session_data
            else:
                logger.warning(f"Chat session {chat_id} not found")
                return None
        except Exception as e:
            logger.error(f"Failed to load session {chat_id}: {str(e)}")
            raise Exception(f"Failed to load chat session {chat_id}")
    
    def delete_chat(self, chat_id: str) -> bool:
        """Delete a chat session"""
        try:
            success = self.redis_manager.delete_session(chat_id)
            if success:
                logger.info(f"Chat session {chat_id} deleted successfully")
            return success
        except Exception as e:
            logger.error(f"Failed to delete chat session {chat_id}: {str(e)}")
            return False
    
    def list_chats(self) -> List[Dict[str, Any]]:
        """List all available chat sessions"""
        try:
            return self.redis_manager.list_sessions()
        except Exception as e:
            logger.error(f"Failed to list chat sessions: {str(e)}")
            return []
    
    def get_chat_title(self, chat_id: str) -> str:
        """Get the title of a chat session"""
        try:
            session_data = self.redis_manager.load_session(chat_id)
            if session_data:
                return session_data.get("title", f"Chat {chat_id[:8]}")
            return f"Chat {chat_id[:8]}"
        except Exception as e:
            logger.error(f"Failed to get chat title for {chat_id}: {str(e)}")
            return f"Chat {chat_id[:8]}"
