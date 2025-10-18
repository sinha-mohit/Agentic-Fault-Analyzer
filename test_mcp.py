#!/usr/bin/env python3
"""
Simple test script for MCP integration
"""

import asyncio
import os
from dotenv import load_dotenv
from src.services.mcp_service import mcp_service

# Load environment variables
load_dotenv()

async def test_mcp():
    """Test MCP service initialization"""
    print("🧪 Testing MCP Service...")
    
    try:
        # Initialize MCP service
        await mcp_service.initialize()
        
        # Get status
        status = mcp_service.get_status()
        print(f"✅ MCP Status: {status}")
        
        # List available tools
        tools = mcp_service.get_tools()
        print(f"🔧 Available tools: {len(tools)}")
        
        for tool in tools:
            print(f"  • {tool.name}: {tool.description}")
        
        # Close connections
        await mcp_service.close()
        print("✅ MCP test completed successfully!")
        
    except Exception as e:
        print(f"❌ MCP test failed: {str(e)}")
        print("💡 Make sure you have:")
        print("  - Node.js installed (for MCP servers)")
        print("  - GITHUB_TOKEN in your .env file (optional)")
        print("  - Internet connection for downloading MCP servers")

if __name__ == "__main__":
    asyncio.run(test_mcp())
