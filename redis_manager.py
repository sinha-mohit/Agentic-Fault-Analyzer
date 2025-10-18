"""
Redis connection manager following Singleton pattern.
Handles Redis connections, health checks, and TTL management.
"""

import os
import json
import logging
from typing import Optional, Dict, Any, List
import redis
from redis.exceptions import ConnectionError, RedisError


class RedisManager:
    """Redis connection manager following Singleton pattern."""
    
    _instance = None
    _client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RedisManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.host = os.getenv('REDIS_HOST', 'localhost')
            self.port = int(os.getenv('REDIS_PORT', '6379'))
            self.db = int(os.getenv('REDIS_DB', '0'))
            self.session_ttl_days = int(os.getenv('SESSION_TTL_DAYS', '7'))
            self.session_ttl_seconds = self.session_ttl_days * 24 * 60 * 60
            self.initialized = True
    
    def get_client(self) -> redis.Redis:
        """Get or create Redis client."""
        if self._client is None:
            try:
                self._client = redis.Redis(
                    host=self.host,
                    port=self.port,
                    db=self.db,
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_timeout=5,
                    retry_on_timeout=True
                )
                # Test connection
                self._client.ping()
                logging.info(f"Connected to Redis at {self.host}:{self.port}")
            except ConnectionError as e:
                logging.error(f"Failed to connect to Redis: {str(e)}")
                raise
            except Exception as e:
                logging.error(f"Unexpected Redis error: {str(e)}")
                raise
        return self._client
    
    def health_check(self) -> bool:
        """Check if Redis connection is healthy."""
        try:
            client = self.get_client()
            client.ping()
            return True
        except Exception as e:
            logging.error(f"Redis health check failed: {str(e)}")
            return False
    
    def close_connection(self):
        """Close Redis connection."""
        if self._client:
            self._client.close()
            self._client = None
            logging.info("Redis connection closed")
    
    def set_session(self, session_id: str, session_data: Dict[str, Any]) -> bool:
        """Store chat session data with TTL."""
        try:
            client = self.get_client()
            key = f"chat_session:{session_id}"
            client.hset(key, mapping=session_data)
            client.expire(key, self.session_ttl_seconds)
            logging.info(f"Stored session {session_id} with TTL {self.session_ttl_days} days")
            return True
        except Exception as e:
            logging.error(f"Failed to store session {session_id}: {str(e)}")
            return False
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve chat session data."""
        try:
            client = self.get_client()
            key = f"chat_session:{session_id}"
            session_data = client.hgetall(key)
            if session_data:
                # Parse JSON fields
                if 'messages' in session_data:
                    session_data['messages'] = json.loads(session_data['messages'])
                return session_data
            return None
        except Exception as e:
            logging.error(f"Failed to retrieve session {session_id}: {str(e)}")
            return None
    
    def delete_session(self, session_id: str) -> bool:
        """Delete chat session."""
        try:
            client = self.get_client()
            key = f"chat_session:{session_id}"
            result = client.delete(key)
            logging.info(f"Deleted session {session_id}")
            return result > 0
        except Exception as e:
            logging.error(f"Failed to delete session {session_id}: {str(e)}")
            return False
    
    def list_sessions(self) -> List[Dict[str, Any]]:
        """List all chat sessions."""
        try:
            client = self.get_client()
            pattern = "chat_session:*"
            keys = client.keys(pattern)
            sessions = []
            
            for key in keys:
                session_id = key.replace("chat_session:", "")
                session_data = client.hgetall(key)
                if session_data:
                    # Parse JSON fields
                    if 'messages' in session_data:
                        session_data['messages'] = json.loads(session_data['messages'])
                    session_data['session_id'] = session_id
                    sessions.append(session_data)
            
            # Sort by last_updated (newest first)
            sessions.sort(key=lambda x: x.get('last_updated', ''), reverse=True)
            return sessions
        except Exception as e:
            logging.error(f"Failed to list sessions: {str(e)}")
            return []
    
    def get_redis_client(self) -> redis.Redis:
        """Get Redis client for LangGraph RedisSaver."""
        return self.get_client()


# Global instance
redis_manager = RedisManager()
