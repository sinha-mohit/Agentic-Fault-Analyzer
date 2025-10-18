"""
LLM Service for handling AI model interactions
Following Single Responsibility Principle
"""

import logging
from typing import List
from langchain_core.messages import HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from config.settings import settings

logger = logging.getLogger(__name__)

class LLMService:
    """Service for handling LLM interactions"""
    
    def __init__(self):
        self.llm = None
        self._initialize_llm()
    
    def _initialize_llm(self):
        """Initialize the LLM model"""
        try:
            logger.info("Initializing Google Gemini LLM...")
            self.llm = ChatGoogleGenerativeAI(
                model=settings.LLM_MODEL,
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS,
                google_api_key=settings.GOOGLE_API_KEY
            )
            logger.info("LLM initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize LLM: {str(e)}")
            raise
    
    def generate_response(self, messages: List[tuple], user_input: str) -> str:
        """
        Generate AI response using the LLM
        
        Args:
            messages: List of (role, content) tuples
            user_input: The user's input message
            
        Returns:
            The assistant response
        """
        try:
            logger.info(f"Processing user input: {user_input[:50]}...")
            
            # Create messages list for LLM
            llm_messages = []
            for role, content in messages:
                if role == "user":
                    llm_messages.append(HumanMessage(content=content))
                elif role == "assistant":
                    llm_messages.append(AIMessage(content=content))
            
            # Add current user message
            llm_messages.append(HumanMessage(content=user_input))
            
            # Generate response using the LLM
            response = self.llm.invoke(llm_messages)
            
            logger.info(f"Response generated successfully: {len(response.content)} characters")
            return response.content
                    
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            raise Exception(f"Error generating response: {str(e)}")
    
    def is_initialized(self) -> bool:
        """Check if LLM is properly initialized"""
        return self.llm is not None
