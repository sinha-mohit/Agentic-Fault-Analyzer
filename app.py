"""
Simple Streamlit Chatbot with Google Gemini
Features:
- Simple chat interface
- Google Gemini integration
- Session state management
- Clean UI
- In-memory chat history
"""

import os
import time
import json
import uuid
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List, Tuple
import streamlit as st
from dotenv import load_dotenv
from langgraph.checkpoint.redis import RedisSaver
import redis
from langgraph.prebuilt import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, AIMessage
from redis_manager import redis_manager

# Configure logging
logging.basicConfig(level=logging.INFO)

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .stChatMessage {
        border-radius: 10px;
        margin: 10px 0;
    }
    .loading-spinner {
        display: inline-block;
        width: 20px;
        height: 20px;
        border: 3px solid #f3f3f3;
        border-top: 3px solid #3498db;
        border-radius: 50%;
        animation: spin 1s linear infinite;
    }
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize all session state variables with proper defaults"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    if "current_chat_id" not in st.session_state:
        st.session_state.current_chat_id = None
    
    if "checkpointer" not in st.session_state:
        try:
            # Check Redis connection
            if not redis_manager.health_check():
                st.error("Redis connection failed. Please ensure Redis is running.")
                st.stop()
            
            # Create Redis URL for RedisSaver
            redis_url = f"redis://{redis_manager.host}:{redis_manager.port}/{redis_manager.db}"
            st.session_state.checkpointer = RedisSaver.from_conn_string(redis_url)
            logging.info("Redis checkpointer initialized successfully")
        except Exception as e:
            logging.error(f"Failed to initialize Redis checkpointer: {str(e)}")
            st.error(f"Failed to initialize Redis checkpointer: {str(e)}")
            st.stop()
    
    if "llm" not in st.session_state:
        try:
            logging.info("Initializing Google Gemini LLM...")
            st.session_state.llm = ChatGoogleGenerativeAI(
                model="gemini-2.0-flash-exp",
                temperature=0.7,
                max_tokens=2048,
                google_api_key=os.getenv("GOOGLE_API_KEY")
            )
            logging.info("LLM initialized successfully")
        except Exception as e:
            logging.error(f"Failed to initialize LLM: {str(e)}")
            st.error(f"Failed to initialize LLM: {str(e)}")
            st.stop()
    
    if "config" not in st.session_state:
        st.session_state.config = {"configurable": {"thread_id": "main_thread"}}
    
    if "agent" not in st.session_state:
        try:
            logging.info("Creating LangGraph agent...")
            st.session_state.agent = create_react_agent(
                st.session_state.llm, 
                tools=[], 
                checkpointer=st.session_state.checkpointer,
                prompt="""You are a helpful AI assistant. Provide accurate, helpful, and concise responses. 
                If you don't know something, say so rather than making up information."""
            )
            logging.info("Agent created successfully")
        except Exception as e:
            logging.error(f"Failed to create agent: {str(e)}")
            st.error(f"Failed to create agent: {str(e)}")
            st.stop()

def display_chat_history():
    """Display the chat history with proper formatting"""
    for role, message in st.session_state.messages:
        with st.chat_message(role):
            st.markdown(message)

def stream_agent_response(user_input: str) -> str:
    """
    Stream the agent's response with proper error handling and loading states
    
    Args:
        user_input: The user's input message
        
    Returns:
        The complete assistant response
    """
    assistant_response = ""
    
    try:
        logging.info(f"Processing user input: {user_input[:50]}...")
        with st.chat_message("assistant"):
            # Create placeholder for streaming response
            message_placeholder = st.empty()
            
            # Add loading indicator
            with message_placeholder.container():
                st.markdown("🤖 Thinking...")
                time.sleep(0.5)  # Brief pause for UX
            
            # Stream the response
            for event in st.session_state.agent.stream(
                {"messages": [HumanMessage(content=user_input)]}, 
                st.session_state.config
            ):
                for node_name, node_output in event.items():
                    if isinstance(node_output, dict) and "messages" in node_output:
                        # Get the latest message content
                        messages = node_output["messages"]
                        if messages and hasattr(messages[-1], 'content'):
                            new_text = messages[-1].content
                            if new_text and new_text != assistant_response:
                                # Only update if we have new content
                                assistant_response = new_text
                                message_placeholder.markdown(assistant_response)
            
            # If no streaming content was received, show a fallback
            if not assistant_response:
                logging.warning("No response content received from agent")
                assistant_response = "I apologize, but I couldn't generate a response. Please try again."
                message_placeholder.markdown(assistant_response)
            
            logging.info(f"Response generated successfully: {len(assistant_response)} characters")
                
    except Exception as e:
        logging.error(f"Error generating response: {str(e)}")
        st.error(f"Error generating response: {str(e)}")
        assistant_response = "I encountered an error while processing your request. Please try again."
        with st.chat_message("assistant"):
            st.markdown(assistant_response)
    
    return assistant_response

def create_new_chat():
    """Create a new chat session"""
    # Save current chat if it has messages
    if st.session_state.messages:
        save_current_chat()
    
    # Generate new chat ID
    new_chat_id = str(uuid.uuid4())
    chat_title = f"Chat {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    logging.info(f"Creating new chat session: {chat_title}")
    
    # Create new session
    st.session_state.current_chat_id = new_chat_id
    st.session_state.messages = []
    st.session_state.config = {"configurable": {"thread_id": new_chat_id}}
    
    # Store in Redis
    session_data = {
        "title": chat_title,
        "messages": json.dumps([]),
        "created_at": datetime.now().isoformat(),
        "last_updated": datetime.now().isoformat()
    }
    redis_manager.set_session(new_chat_id, session_data)
    
    st.rerun()

def save_current_chat():
    """Save the current chat session"""
    if st.session_state.current_chat_id and st.session_state.messages:
        # Get existing session data
        existing_session = redis_manager.get_session(st.session_state.current_chat_id)
        if existing_session:
            title = existing_session.get("title", f"Chat {datetime.now().strftime('%Y-%m-%d %H:%M')}")
            created_at = existing_session.get("created_at", datetime.now().isoformat())
        else:
            title = f"Chat {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            created_at = datetime.now().isoformat()
        
        session_data = {
            "title": title,
            "messages": json.dumps(st.session_state.messages),
            "created_at": created_at,
            "last_updated": datetime.now().isoformat()
        }
        redis_manager.set_session(st.session_state.current_chat_id, session_data)

def load_chat_session(chat_id: str):
    """Load a specific chat session"""
    # Save current chat before switching
    if st.session_state.messages:
        save_current_chat()
    
    # Load the selected chat from Redis
    session = redis_manager.get_session(chat_id)
    if session:
        st.session_state.current_chat_id = chat_id
        st.session_state.messages = session["messages"]
        st.session_state.config = {"configurable": {"thread_id": chat_id}}
        st.rerun()
    else:
        st.error(f"Chat session {chat_id} not found")

def delete_chat_session(chat_id: str):
    """Delete a chat session"""
    success = redis_manager.delete_session(chat_id)
    if success:
        # If we're deleting the current chat, create a new one
        if st.session_state.current_chat_id == chat_id:
            create_new_chat()
        else:
            st.rerun()
    else:
        st.error(f"Failed to delete chat session {chat_id}")

def rename_chat_session(chat_id: str, new_title: str):
    """Rename a chat session"""
    session = redis_manager.get_session(chat_id)
    if session:
        session["title"] = new_title
        session["last_updated"] = datetime.now().isoformat()
        redis_manager.set_session(chat_id, session)
        st.rerun()
    else:
        st.error(f"Chat session {chat_id} not found")

def clear_chat_history():
    """Clear the chat history and reset the conversation"""
    st.session_state.messages = []
    st.session_state.config = {"configurable": {"thread_id": f"thread_{int(time.time())}"}}
    st.rerun()

def main():
    """Main application function"""
    # Initialize session state
    initialize_session_state()
    
    # Create initial chat if none exists
    if not st.session_state.current_chat_id:
        create_new_chat()
    
    # Sidebar for controls and chat history
    with st.sidebar:
        st.title("🤖 Chatbot")
        
        # New Chat Button
        if st.button("➕ New Chat", type="primary", use_container_width=True):
            create_new_chat()
        
        st.markdown("---")
        
        # Chat History Section
        st.markdown("### 💬 Chat History")
        
        # Load sessions from Redis
        sessions = redis_manager.list_sessions()
        
        if sessions:
            for session in sessions:
                chat_id = session["session_id"]
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    # Highlight current chat
                    if chat_id == st.session_state.current_chat_id:
                        st.button(
                            f"📌 {session['title']}",
                            key=f"chat_{chat_id}",
                            use_container_width=True,
                            type="primary"
                        )
                    else:
                        if st.button(
                            session['title'],
                            key=f"chat_{chat_id}",
                            use_container_width=True
                        ):
                            load_chat_session(chat_id)
                
                with col2:
                    # Delete button for each chat
                    if st.button("🗑️", key=f"delete_{chat_id}", help="Delete this chat"):
                        delete_chat_session(chat_id)
                
                # Show last message preview
                if session.get('messages'):
                    messages = session['messages']
                    if messages:
                        last_message = messages[-1][1]
                        preview = last_message[:50] + "..." if len(last_message) > 50 else last_message
                        st.caption(f"💬 {preview}")
                
        else:
            st.info("No chat history yet. Start a conversation!")
        
        st.markdown("---")
        st.markdown("### Instructions")
        st.markdown("""
        - Click "New Chat" to start a fresh conversation
        - Click on any chat in history to continue it
        - Use the delete button to remove old chats
        """)
    
    # Main chat interface
    st.title("🤖 AI Chatbot")
    
    # Show current chat title
    if st.session_state.current_chat_id:
        current_session = redis_manager.get_session(st.session_state.current_chat_id)
        if current_session:
            current_title = current_session["title"]
            st.markdown(f"**Current Chat:** {current_title}")
    
    st.markdown("Ask me anything! I'm here to help.")
    
    # Display chat history
    display_chat_history()
    
    # Chat input
    if prompt := st.chat_input("Type your message here..."):
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Add user message to session state
        st.session_state.messages.append(("user", prompt))
        
        # Generate and display assistant response
        with st.spinner("Generating response..."):
            assistant_response = stream_agent_response(prompt)
        
        # Add assistant response to session state
        st.session_state.messages.append(("assistant", assistant_response))
        
        # Auto-save the chat after each interaction
        save_current_chat()

if __name__ == "__main__":
    main()