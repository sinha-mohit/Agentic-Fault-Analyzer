"""
Redis client utility for chat session management
"""

import os
import json
import logging
from typing import Dict, Any, Optional, List
import redis
from datetime import datetime

logger = logging.getLogger(__name__)

class RedisChatManager:
    """Redis-based chat session manager"""
    
    def __init__(self):
        self.redis_client = None
        self._connect()
    
    def _connect(self):
        """Establish Redis connection"""
        try:
            redis_host = os.getenv("REDIS_HOST", "localhost")
            redis_port = int(os.getenv("REDIS_PORT", "6380"))
            redis_db = int(os.getenv("REDIS_DB", "0"))
            
            self.redis_client = redis.Redis(
                host=redis_host,
                port=redis_port,
                db=redis_db,
                decode_responses=True
            )
            
            # Test connection
            self.redis_client.ping()
            logger.info(f"Connected to Redis at {redis_host}:{redis_port}/{redis_db}")
            
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {str(e)}")
            self.redis_client = None
            raise
    
    def health_check(self) -> bool:
        """Check Redis connection health"""
        if not self.redis_client:
            return False
        try:
            return self.redis_client.ping()
        except:
            return False
    
    def create_session(self, session_id: str, title: str) -> bool:
        """Create a new chat session"""
        try:
            session_data = {
                "title": title,
                "messages": json.dumps([]),
                "created_at": datetime.now().isoformat(),
                "last_updated": datetime.now().isoformat()
            }
            
            # Set session with TTL
            ttl_days = int(os.getenv("SESSION_TTL_DAYS", "7"))
            ttl_seconds = ttl_days * 24 * 60 * 60
            
            self.redis_client.hset(f"session:{session_id}", mapping=session_data)
            self.redis_client.expire(f"session:{session_id}", ttl_seconds)
            
            logger.info(f"Session {session_id} created with TTL {ttl_days} days")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create session {session_id}: {str(e)}")
            return False
    
    def save_session(self, session_id: str, messages: List, title: Optional[str] = None) -> bool:
        """Save chat session messages"""
        try:
            # Get existing session data
            existing_session = self.redis_client.hgetall(f"session:{session_id}")
            
            if existing_session:
                session_title = title or existing_session.get("title", f"Chat {session_id[:8]}")
                created_at = existing_session.get("created_at", datetime.now().isoformat())
            else:
                session_title = title or f"Chat {session_id[:8]}"
                created_at = datetime.now().isoformat()
            
            session_data = {
                "title": session_title,
                "messages": json.dumps(messages),
                "created_at": created_at,
                "last_updated": datetime.now().isoformat()
            }
            
            # Save with TTL
            ttl_days = int(os.getenv("SESSION_TTL_DAYS", "7"))
            ttl_seconds = ttl_days * 24 * 60 * 60
            
            self.redis_client.hset(f"session:{session_id}", mapping=session_data)
            self.redis_client.expire(f"session:{session_id}", ttl_seconds)
            
            logger.info(f"Session {session_id} saved successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save session {session_id}: {str(e)}")
            return False
    
    def load_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Load chat session data"""
        try:
            session_data = self.redis_client.hgetall(f"session:{session_id}")
            
            if session_data:
                # Parse messages from JSON
                if "messages" in session_data:
                    session_data["messages"] = json.loads(session_data["messages"])
                else:
                    session_data["messages"] = []
                
                return session_data
            return None
            
        except Exception as e:
            logger.error(f"Failed to load session {session_id}: {str(e)}")
            return None
    
    def delete_session(self, session_id: str) -> bool:
        """Delete a chat session"""
        try:
            self.redis_client.delete(f"session:{session_id}")
            logger.info(f"Session {session_id} deleted successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete session {session_id}: {str(e)}")
            return False
    
    def list_sessions(self) -> List[Dict[str, Any]]:
        """List all available chat sessions"""
        sessions = []
        try:
            # Get all session keys
            for key in self.redis_client.scan_iter("session:*"):
                session_id = key.replace("session:", "")
                
                # Get session data
                session_data = self.redis_client.hgetall(key)
                
                if session_data:
                    # Get last message for preview
                    last_message = ""
                    if "messages" in session_data:
                        try:
                            messages = json.loads(session_data["messages"])
                            if messages:
                                last_message = messages[-1][1][:50] if len(messages[-1]) > 1 else ""
                        except:
                            pass
                    
                    sessions.append({
                        'session_id': session_id,
                        'title': session_data.get('title', f"Chat {session_id[:8]}"),
                        'last_message': last_message,
                        'created_at': session_data.get('created_at', ''),
                        'last_updated': session_data.get('last_updated', '')
                    })
            
            # Sort by last updated (newest first)
            sessions.sort(key=lambda x: x.get('last_updated', ''), reverse=True)
            
        except Exception as e:
            logger.error(f"Failed to list sessions: {str(e)}")
        
        return sessions

# Global instance
redis_manager = RedisChatManager()
