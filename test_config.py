#!/usr/bin/env python3
"""
Test script to verify configuration settings
"""

from config.settings import settings

def test_configuration():
    """Test all configuration settings"""
    print("🧪 Testing Configuration Settings...")
    
    print(f"📊 Google AI: {'✅' if settings.GOOGLE_API_KEY else '❌'}")
    print(f"🗄️  Redis: {settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}")
    print(f"🌐 Streamlit: {settings.APP_STREAMLIT_HOST}:{settings.APP_STREAMLIT_PORT}")
    print(f"🤖 LLM: {settings.LLM_MODEL} (temp: {settings.LLM_TEMPERATURE}, max_tokens: {settings.LLM_MAX_TOKENS})")
    print(f"🔧 MCP Enabled: {'✅' if settings.MCP_ENABLED else '❌'}")
    print(f"🐙 GitHub MCP: {'✅' if settings.MCP_GITHUB_ENABLED else '❌'}")
    print(f"📁 Filesystem MCP: {'✅' if settings.MCP_FILESYSTEM_ENABLED else '❌'}")
    print(f"📂 Allowed Dirs: {settings.MCP_FILESYSTEM_ALLOWED_DIRS}")
    print(f"⏰ Session TTL: {settings.SESSION_TTL_DAYS} days")
    
    print("\n🎯 Configuration Summary:")
    if settings.MCP_ENABLED:
        print("✅ MCP integration is enabled")
        if settings.MCP_GITHUB_ENABLED:
            print("✅ GitHub tools will be available (if token provided)")
        if settings.MCP_FILESYSTEM_ENABLED:
            print("✅ Filesystem tools will be available")
    else:
        print("⚠️  MCP integration is disabled")

if __name__ == "__main__":
    test_configuration()
