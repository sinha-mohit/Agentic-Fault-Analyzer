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
    LLM_MODEL = os.getenv("LLM_MODEL", "gemini-2.0-flash-exp")
    LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))
    LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "2048"))
    
    # MCP Configuration
    MCP_ENABLED = os.getenv("MCP_ENABLED", "true").lower() == "true"
    MCP_GITHUB_ENABLED = os.getenv("MCP_GITHUB_ENABLED", "true").lower() == "true"
    MCP_FILESYSTEM_ENABLED = os.getenv("MCP_FILESYSTEM_ENABLED", "true").lower() == "true"
    MCP_FILESYSTEM_ALLOWED_DIRS = os.getenv("MCP_FILESYSTEM_ALLOWED_DIRS", os.getcwd())
    MCP_ELASTICSEARCH_ENABLED = os.getenv("MCP_ELASTICSEARCH_ENABLED", "false").lower() == "true"
    ELASTICSEARCH_URL = os.getenv("ELASTICSEARCH_URL", "http://host.docker.internal:9200")
    
    @classmethod
    def validate(cls):
        """Validate required settings"""
        if not cls.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY is required")
        return True

# Global settings instance
settings = Settings()
