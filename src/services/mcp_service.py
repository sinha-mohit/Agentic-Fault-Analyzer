"""
MCP Service for handling Model Context Protocol server connections
Following Single Responsibility Principle
"""

import asyncio
import logging
import os
from typing import Dict, Any, List, Optional
from langchain_mcp_adapters.client import MultiServerMCPClient
from config.settings import settings

logger = logging.getLogger(__name__)

class MCPService:
    """Service for managing MCP server connections and tools"""
    
    def __init__(self):
        self.client = None
        self.tools = []
        self._initialized = False
    
    async def initialize(self):
        """Initialize MCP client with configured servers"""
        try:
            logger.info("Initializing MCP client...")
            
            # Check if MCP is enabled
            if not settings.MCP_ENABLED:
                logger.info("MCP is disabled in configuration")
                self._initialized = True
                return
            
            # Configure MCP servers
            server_config = {}
            
            # GitHub server (if enabled and token available)
            if settings.MCP_GITHUB_ENABLED:
                github_token = os.getenv("GITHUB_TOKEN")
                if github_token:
                    server_config["github"] = {
                        "command": "npx",
                        "args": [
                            "-y",
                            "@modelcontextprotocol/server-github"
                        ],
                        "env": {
                            "GITHUB_PERSONAL_ACCESS_TOKEN": github_token
                        },
                        "transport": "stdio"
                    }
                    logger.info("GitHub MCP server configured")
                else:
                    logger.warning("GITHUB_TOKEN not found, GitHub MCP server will be disabled")
            else:
                logger.info("GitHub MCP server disabled in configuration")
            
            # Filesystem server (if enabled)
            if settings.MCP_FILESYSTEM_ENABLED:
                allowed_dirs = settings.MCP_FILESYSTEM_ALLOWED_DIRS
                server_config["filesystem"] = {
                    "command": "npx",
                    "args": [
                        "-y",
                        "@modelcontextprotocol/server-filesystem",
                        allowed_dirs
                    ],
                    "transport": "stdio"
                }
                logger.info(f"Filesystem MCP server configured for: {allowed_dirs}")
            else:
                logger.info("Filesystem MCP server disabled in configuration")
            
            # Elasticsearch server (if enabled)
            if settings.MCP_ELASTICSEARCH_ENABLED:
                server_config["elasticsearch-mcp-server"] = {
                    "url": "http://localhost:8089/mcp",
                    "transport": "streamable_http"
                }
                logger.info("Elasticsearch MCP server configured with HTTP transport")
            else:
                logger.info("Elasticsearch MCP server disabled in configuration")
            
            # Initialize MCP client
            self.client = MultiServerMCPClient(server_config)
            
            # Get available tools
            self.tools = await self.client.get_tools()
            
            self._initialized = True
            logger.info(f"MCP client initialized with {len(self.tools)} tools")
            
        except Exception as e:
            logger.error(f"Failed to initialize MCP client: {str(e)}")
            self._initialized = False
            raise
    
    def is_initialized(self) -> bool:
        """Check if MCP service is properly initialized"""
        return self._initialized and self.client is not None
    
    def get_tools(self) -> List[Any]:
        """Get available MCP tools"""
        if not self.is_initialized():
            logger.warning("MCP service not initialized")
            return []
        return self.tools
    
    def get_tool_names(self) -> List[str]:
        """Get names of available tools"""
        if not self.tools:
            return []
        return [tool.name for tool in self.tools]
    
    async def close(self):
        """Close MCP client connections"""
        if self.client:
            try:
                # Check if client has a close method
                if hasattr(self.client, 'close'):
                    await self.client.close()
                else:
                    # For MultiServerMCPClient, we don't need to close explicitly
                    logger.info("MCP client connections closed")
            except Exception as e:
                logger.error(f"Error closing MCP client: {str(e)}")
    
    def get_status(self) -> Dict[str, Any]:
        """Get MCP service status"""
        return {
            "initialized": self._initialized,
            "tools_count": len(self.tools),
            "tool_names": self.get_tool_names()
        }

# Global MCP service instance
mcp_service = MCPService()
