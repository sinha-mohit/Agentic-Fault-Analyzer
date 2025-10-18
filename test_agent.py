#!/usr/bin/env python3
"""
Test script to verify MCP agent integration
"""

import asyncio
import os
from dotenv import load_dotenv
from src.services.session_service import SessionStateService

# Load environment variables
load_dotenv()

def test_agent_integration():
    """Test if the agent is properly configured with MCP tools"""
    print("🧪 Testing Agent Integration...")
    
    try:
        # Initialize session service (this initializes MCP and LLM)
        session_service = SessionStateService()
        
        # Get MCP status
        mcp_status = session_service.get_mcp_status()
        print(f"📊 MCP Status: {mcp_status}")
        
        # Check if agent is available
        llm_service = session_service.get_llm_service()
        if llm_service:
            print(f"🤖 LLM Initialized: {llm_service.is_initialized()}")
            print(f"🔧 Agent Available: {llm_service.has_agent()}")
            print(f"🛠️  Tools Count: {llm_service.get_tools_count()}")
            print(f"📝 Tool Names: {llm_service.get_tool_names()[:5]}...")  # Show first 5
            
            if llm_service.has_agent():
                print("✅ Agent with MCP tools is properly configured!")
            else:
                print("⚠️  Agent not available - falling back to basic LLM")
        else:
            print("❌ LLM service not initialized")
            
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_agent_integration()
