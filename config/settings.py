"""
Application configuration settings
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    """Application settings"""
    
    # Google AI Configuration
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    
    # Redis Configuration
    REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT = int(os.getenv("REDIS_PORT", "6380"))
    REDIS_DB = int(os.getenv("REDIS_DB", "0"))
    SESSION_TTL_DAYS = int(os.getenv("SESSION_TTL_DAYS", "7"))
    
    # Streamlit Configuration
    APP_STREAMLIT_PORT = int(os.getenv("APP_STREAMLIT_PORT", "8501"))
    APP_STREAMLIT_HOST = os.getenv("APP_STREAMLIT_HOST", "0.0.0.0")
    
    # LLM Configuration
    LLM_MODEL = "gemini-2.0-flash-exp"
    LLM_TEMPERATURE = 0.7
    LLM_MAX_TOKENS = 2048
    
    @classmethod
    def validate(cls):
        """Validate required settings"""
        if not cls.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY is required")
        return True

# Global settings instance
settings = Settings()
