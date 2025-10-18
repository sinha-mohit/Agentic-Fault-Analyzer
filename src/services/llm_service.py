"""
LLM Service for handling AI model interactions
Following Single Responsibility Principle
"""

import logging
from typing import List, Optional
from langchain_core.messages import HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from config.settings import settings

logger = logging.getLogger(__name__)

class LLMService:
    """Service for handling LLM interactions"""
    
    def __init__(self, mcp_tools: Optional[List] = None):
        self.llm = None
        self.agent = None
        self.mcp_tools = mcp_tools or []
        self._initialize_llm()
        self._initialize_agent()
    
    def _initialize_llm(self):
        """Initialize the LLM model"""
        try:
            logger.info("Initializing Google Gemini LLM...")
            self.llm = ChatGoogleGenerativeAI(
                model=settings.LLM_MODEL,
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS,
                google_api_key=settings.GOOGLE_API_KEY,
                include_thoughts=True  # Enable thinking for MCP tools
            )
            logger.info("LLM initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize LLM: {str(e)}")
            raise
    
    def _initialize_agent(self):
        """Initialize the LangGraph agent with MCP tools"""
        try:
            if self.mcp_tools:
                logger.info(f"Initializing agent with {len(self.mcp_tools)} MCP tools...")
                # Use InMemorySaver for agent checkpointing (Redis has compatibility issues)
                # Chat history is still stored in Redis via redis_client.py
                from langgraph.checkpoint.memory import InMemorySaver
                checkpointer = InMemorySaver()
                logger.info("Using InMemorySaver for agent checkpointing (Redis checkpointer has compatibility issues)")
                
                self.agent = create_react_agent(
                    self.llm, 
                    self.mcp_tools, 
                    checkpointer=checkpointer,
                    prompt="""You are a helpful AI assistant with access to powerful tools through the Model Context Protocol (MCP).

You have access to various tools that can help you:
- GitHub operations (repositories, issues, pull requests, code search)
- Filesystem operations (reading, writing, searching files)
- Elasticsearch operations (search, analytics, data queries)

IMPORTANT: You are a general-purpose AI assistant. You can answer ANY question using your built-in knowledge, including:
- General knowledge questions (like "who is dhoni?", "what is the capital of France?")
- Historical facts and current events
- Science, technology, and academic topics
- Personal questions and advice
- Creative writing and problem-solving

Tool usage guidelines:
- Use GitHub tools ONLY when users ask about GitHub repositories, issues, pull requests, or code
- Use filesystem tools ONLY when users ask about file operations, reading files, or directory operations  
- Use Elasticsearch tools ONLY when users ask about search, analytics, or data queries
- For ALL other questions, use your built-in knowledge and provide helpful, accurate responses

You should be helpful and answer questions naturally, just like a knowledgeable human assistant would."""
                )
                logger.info("Agent with MCP tools initialized successfully")
            else:
                logger.info("No MCP tools available, using basic LLM")
        except Exception as e:
            logger.error(f"Failed to initialize agent: {str(e)}")
            # Fallback to basic LLM without tools
            self.agent = None
    
    def generate_response(self, messages: List[tuple], user_input: str, config: dict = None) -> str:
        """
        Generate AI response using the LLM or agent
        
        Args:
            messages: List of (role, content) tuples
            user_input: The user's input message
            config: LangGraph configuration for agent
            
        Returns:
            The assistant response
        """
        try:
            logger.info(f"Processing user input: {user_input[:50]}...")
            
            # Use agent if available and tools are present
            if self.agent and self.mcp_tools:
                return self._generate_agent_response(messages, user_input, config)
            else:
                return self._generate_basic_response(messages, user_input)
                    
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            raise Exception(f"Error generating response: {str(e)}")
    
    def _generate_agent_response(self, messages: List[tuple], user_input: str, config: dict = None) -> str:
        """Generate response using LangGraph agent with MCP tools"""
        try:
            import asyncio
            import traceback
            
            # Create default config if not provided
            if not config:
                config = {"configurable": {"thread_id": "default"}}
            
            logger.info(f"Using agent with {len(self.mcp_tools)} tools for input: {user_input[:50]}...")
            
            # Enhance prompt for tool-related questions
            enhanced_input = user_input
            if any(keyword in user_input.lower() for keyword in ['tools', 'capabilities', 'what can you do', 'mcp']):
                enhanced_input = f"""User is asking about your capabilities and tools. Please use your available tools to discover and list what you can do. 

Original question: {user_input}

Please:
1. Use your tools to discover your capabilities
2. List the specific tools you have access to
3. Provide examples of what you can help with
4. Be specific about GitHub and filesystem operations you can perform"""
                logger.info("Enhanced prompt for tool discovery")
            
            # Check if we're already in an event loop
            try:
                loop = asyncio.get_running_loop()
                logger.info("Already in event loop, using asyncio.create_task")
                # We're already in an event loop, so we need to handle this differently
                return self._generate_agent_response_sync(messages, user_input, config, enhanced_input)
            except RuntimeError:
                # No event loop running, we can create one
                logger.info("No event loop running, creating new one")
                return self._generate_agent_response_async(messages, user_input, config, enhanced_input)
                
        except Exception as e:
            logger.error(f"Error in agent response: {str(e)}")
            logger.error(f"Traceback: {traceback.format_exc()}")
            # Fallback to basic response
            return self._generate_basic_response([], user_input)
    
    def _generate_agent_response_async(self, messages: List[tuple], user_input: str, config: dict, enhanced_input: str) -> str:
        """Generate agent response when no event loop is running"""
        import asyncio
        import traceback
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            # Build conversation history for the agent
            conversation_messages = []
            for role, content in messages:
                if role == "user":
                    conversation_messages.append(HumanMessage(content=content))
                elif role == "assistant":
                    conversation_messages.append(AIMessage(content=content))
            
            # Add current user message
            conversation_messages.append(HumanMessage(content=enhanced_input))
            
            async def run_agent():
                response_content = ""
                try:
                    logger.info("Starting agent stream...")
                    async for event in self.agent.astream(
                        {"messages": conversation_messages},
                        config=config
                    ):
                        logger.debug(f"Agent event: {event}")
                        for node_name, node_output in event.items():
                            if isinstance(node_output, dict) and "messages" in node_output:
                                messages = node_output["messages"]
                                if messages and hasattr(messages[-1], 'content'):
                                    new_text = messages[-1].content
                                    if new_text and new_text != response_content:
                                        response_content = new_text
                                        logger.debug(f"Updated response: {new_text[:100]}...")
                    logger.info(f"Agent stream completed, final response: {len(response_content)} chars")
                    return response_content
                except Exception as e:
                    logger.error(f"Error in agent stream: {str(e)}")
                    logger.error(f"Traceback: {traceback.format_exc()}")
                    raise
            
            # Run the async function
            response_content = loop.run_until_complete(run_agent())
            
            if not response_content:
                logger.warning("Agent returned empty response, falling back to basic LLM")
                return self._generate_basic_response([], user_input)
            
            logger.info(f"Agent response generated: {len(response_content)} characters")
            return response_content
            
        finally:
            loop.close()
    
    def _generate_agent_response_sync(self, messages: List[tuple], user_input: str, config: dict, enhanced_input: str) -> str:
        """Generate agent response when already in an event loop (fallback to basic)"""
        logger.warning("Cannot run agent in existing event loop, falling back to basic LLM")
        return self._generate_basic_response(messages, user_input)
    
    def _generate_basic_response(self, messages: List[tuple], user_input: str) -> str:
        """Generate basic response without tools"""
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
        
        logger.info(f"Basic response generated: {len(response.content)} characters")
        return response.content
    
    def is_initialized(self) -> bool:
        """Check if LLM is properly initialized"""
        return self.llm is not None
    
    def has_agent(self) -> bool:
        """Check if agent with tools is available"""
        return self.agent is not None
    
    def get_tools_count(self) -> int:
        """Get number of available tools"""
        return len(self.mcp_tools) if self.mcp_tools else 0
    
    def get_tool_names(self) -> List[str]:
        """Get names of available tools"""
        if not self.mcp_tools:
            return []
        return [tool.name for tool in self.mcp_tools]
