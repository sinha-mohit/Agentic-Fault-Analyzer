"""
Session State Service for managing Streamlit session state
Following Single Responsibility Principle
"""

import logging
import asyncio
from typing import List, Optional
import streamlit as st
from .llm_service import LLMService
from .chat_service import ChatService
from .mcp_service import mcp_service
from config.settings import settings

logger = logging.getLogger(__name__)

class SessionStateService:
    """Service for managing Streamlit session state"""
    
    def __init__(self):
        self.llm_service = None
        self.chat_service = ChatService()
        self.mcp_initialized = False
        self._initialize_session_state()
        self._initialize_services()
    
    def _initialize_services(self):
        """Initialize LLM and MCP services"""
        try:
            # Check if MCP is enabled in settings
            if not settings.MCP_ENABLED:
                logger.info("MCP is disabled in configuration, skipping MCP initialization")
                self.mcp_initialized = False
            else:
                # Initialize MCP service
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                try:
                    loop.run_until_complete(mcp_service.initialize())
                    self.mcp_initialized = True
                    logger.info("MCP service initialized successfully")
                    
                    # Log MCP status
                    status = mcp_service.get_status()
                    logger.info(f"MCP Status: {status}")
                    
                except Exception as e:
                    logger.warning(f"MCP service initialization failed: {str(e)}")
                    self.mcp_initialized = False
            
            # Initialize LLM service with MCP tools
            mcp_tools = mcp_service.get_tools() if self.mcp_initialized else []
            logger.info(f"Initializing LLM service with {len(mcp_tools)} MCP tools")
            self.llm_service = LLMService(mcp_tools=mcp_tools)
            
        except Exception as e:
            logger.error(f"Failed to initialize services: {str(e)}")
            # Fallback to basic LLM without MCP
            self.llm_service = LLMService()
            self.mcp_initialized = False
    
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
    
    def get_mcp_status(self) -> dict:
        """Get MCP service status"""
        if self.mcp_initialized and self.llm_service:
            mcp_status = mcp_service.get_status()
            llm_status = {
                "has_agent": self.llm_service.has_agent(),
                "tools_count": self.llm_service.get_tools_count(),
                "tool_names": self.llm_service.get_tool_names()
            }
            return {**mcp_status, **llm_status}
        return {"initialized": False, "tools_count": 0, "tool_names": [], "has_agent": False}
    
    def is_mcp_initialized(self) -> bool:
        """Check if MCP service is initialized"""
        return self.mcp_initialized
