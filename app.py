"""
Simple Streamlit Chatbot with Google Gemini and Redis Chat History
Features:
- Simple chat interface
- Google Gemini integration
- Redis-based chat history persistence
- Session management with TTL
- Clean UI
"""

import os
import time
import uuid
import json
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
import streamlit as st
from dotenv import load_dotenv
import redis
from langchain_core.messages import HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI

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

def get_redis_client():
    """Get Redis client connection"""
    try:
        redis_host = os.getenv("REDIS_HOST", "localhost")
        redis_port = int(os.getenv("REDIS_PORT", "6380"))
        redis_db = int(os.getenv("REDIS_DB", "0"))
        
        client = redis.Redis(
            host=redis_host,
            port=redis_port,
            db=redis_db,
            decode_responses=True
        )
        
        # Test connection
        client.ping()
        return client
    except Exception as e:
        logging.error(f"Failed to connect to Redis: {str(e)}")
        st.error(f"Failed to connect to Redis: {str(e)}")
        st.stop()

def initialize_session_state():
    """Initialize all session state variables with proper defaults"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    if "current_chat_id" not in st.session_state:
        st.session_state.current_chat_id = None
    
    if "redis_client" not in st.session_state:
        st.session_state.redis_client = get_redis_client()
    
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

def display_chat_history():
    """Display the chat history with proper formatting"""
    for role, message in st.session_state.messages:
        with st.chat_message(role):
            st.markdown(message)

def generate_response(user_input: str) -> str:
    """
    Generate AI response using the LLM
    
    Args:
        user_input: The user's input message
        
    Returns:
        The assistant response
    """
    try:
        logging.info(f"Processing user input: {user_input[:50]}...")
        
        # Create messages list for LLM
        messages = []
        for role, content in st.session_state.messages:
            if role == "user":
                messages.append(HumanMessage(content=content))
            elif role == "assistant":
                messages.append(AIMessage(content=content))
        
        # Add current user message
        messages.append(HumanMessage(content=user_input))
        
        # Generate response using the LLM
        response = st.session_state.llm.invoke(messages)
        
        logging.info(f"Response generated successfully: {len(response.content)} characters")
        return response.content
                
    except Exception as e:
        logging.error(f"Error generating response: {str(e)}")
        st.error(f"Error generating response: {str(e)}")
        return "I encountered an error while processing your request. Please try again."

def create_new_chat():
    """Create a new chat session"""
    # Generate new chat ID
    new_chat_id = str(uuid.uuid4())
    chat_title = f"Chat {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    logging.info(f"Creating new chat session: {chat_title}")
    
    # Create new session
    st.session_state.current_chat_id = new_chat_id
    st.session_state.messages = []
    
    # Store session metadata in Redis
    session_data = {
        "title": chat_title,
        "created_at": datetime.now().isoformat(),
        "last_updated": datetime.now().isoformat()
    }
    
    try:
        # Set session metadata with TTL
        ttl_days = int(os.getenv("SESSION_TTL_DAYS", "7"))
        ttl_seconds = ttl_days * 24 * 60 * 60
        
        st.session_state.redis_client.hset(
            f"session:{new_chat_id}",
            mapping=session_data
        )
        st.session_state.redis_client.expire(f"session:{new_chat_id}", ttl_seconds)
        
        logging.info(f"Session {new_chat_id} created with TTL {ttl_days} days")
    except Exception as e:
        logging.error(f"Failed to create session in Redis: {str(e)}")
    
    st.rerun()

def save_current_chat():
    """Save the current chat session"""
    if st.session_state.current_chat_id and st.session_state.messages:
        try:
            # Get existing session data
            existing_session = st.session_state.redis_client.hgetall(f"session:{st.session_state.current_chat_id}")
            
            if existing_session:
                title = existing_session.get("title", f"Chat {datetime.now().strftime('%Y-%m-%d %H:%M')}")
                created_at = existing_session.get("created_at", datetime.now().isoformat())
            else:
                title = f"Chat {datetime.now().strftime('%Y-%m-%d %H:%M')}"
                created_at = datetime.now().isoformat()
            
            # Update session data
            session_data = {
                "title": title,
                "messages": json.dumps(st.session_state.messages),
                "created_at": created_at,
                "last_updated": datetime.now().isoformat()
            }
            
            # Save to Redis with TTL
            ttl_days = int(os.getenv("SESSION_TTL_DAYS", "7"))
            ttl_seconds = ttl_days * 24 * 60 * 60
            
            st.session_state.redis_client.hset(
                f"session:{st.session_state.current_chat_id}",
                mapping=session_data
            )
            st.session_state.redis_client.expire(f"session:{st.session_state.current_chat_id}", ttl_seconds)
            
            logging.info(f"Session {st.session_state.current_chat_id} saved successfully")
        except Exception as e:
            logging.error(f"Failed to save session to Redis: {str(e)}")

def load_chat_session(chat_id: str):
    """Load a specific chat session"""
    try:
        logging.info(f"Loading chat session: {chat_id}")
        
        # Load the selected chat from Redis
        session_data = st.session_state.redis_client.hgetall(f"session:{chat_id}")
        
        if session_data:
            st.session_state.current_chat_id = chat_id
            
            # Load messages
            if "messages" in session_data:
                st.session_state.messages = json.loads(session_data["messages"])
            else:
                st.session_state.messages = []
            
            st.rerun()
        else:
            st.error(f"Chat session {chat_id} not found")
    except Exception as e:
        logging.error(f"Failed to load session {chat_id}: {str(e)}")
        st.error(f"Failed to load chat session {chat_id}")

def delete_chat_session(chat_id: str):
    """Delete a chat session"""
    try:
        # Delete from Redis
        st.session_state.redis_client.delete(f"session:{chat_id}")
        
        # If we're deleting the current chat, create a new one
        if st.session_state.current_chat_id == chat_id:
            create_new_chat()
        else:
            st.rerun()
            
        logging.info(f"Chat session {chat_id} deleted successfully")
    except Exception as e:
        logging.error(f"Failed to delete chat session {chat_id}: {str(e)}")
        st.error(f"Failed to delete chat session {chat_id}")

def list_chat_sessions() -> List[Dict[str, Any]]:
    """List all available chat sessions"""
    sessions = []
    try:
        # Get all session keys
        for key in st.session_state.redis_client.scan_iter("session:*"):
            session_id = key.replace("session:", "")
            
            # Get session data
            session_data = st.session_state.redis_client.hgetall(key)
            
            if session_data:
                # Get last message for preview
                last_message = ""
                if "messages" in session_data:
                    try:
                        messages = json.loads(session_data["messages"])
                        if messages:
                            last_message = messages[-1][1][:50] if len(messages[-1]) > 1 else ""
                    except:
                        pass
                
                sessions.append({
                    'session_id': session_id,
                    'title': session_data.get('title', f"Chat {session_id[:8]}"),
                    'last_message': last_message,
                    'created_at': session_data.get('created_at', ''),
                    'last_updated': session_data.get('last_updated', '')
                })
        
        # Sort by last updated (newest first)
        sessions.sort(key=lambda x: x.get('last_updated', ''), reverse=True)
        
    except Exception as e:
        logging.error(f"Failed to list chat sessions: {str(e)}")
    
    return sessions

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
        sessions = list_chat_sessions()
        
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
                if session.get('last_message'):
                    preview = session['last_message'][:50] + "..." if len(session['last_message']) > 50 else session['last_message']
                    st.caption(f"💬 {preview}")
                
        else:
            st.info("No chat history yet. Start a conversation!")
        
        st.markdown("---")
        st.markdown("### Instructions")
        st.markdown("""
        - Click "New Chat" to start a fresh conversation
        - Click on any chat in history to continue it
        - Use the delete button to remove old chats
        - Chats auto-expire after 7 days
        """)
    
    # Main chat interface
    st.title("🤖 AI Chatbot")
    
    # Show current chat info
    if st.session_state.current_chat_id:
        try:
            session_data = st.session_state.redis_client.hgetall(f"session:{st.session_state.current_chat_id}")
            if session_data:
                current_title = session_data.get("title", f"Chat {st.session_state.current_chat_id[:8]}")
                st.markdown(f"**Current Chat:** {current_title}")
        except:
            st.markdown(f"**Current Chat:** {st.session_state.current_chat_id[:8]}")
    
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
            assistant_response = generate_response(prompt)
        
        # Display assistant response
        with st.chat_message("assistant"):
            st.markdown(assistant_response)
        
        # Add assistant response to session state
        st.session_state.messages.append(("assistant", assistant_response))
        
        # Auto-save the chat after each interaction
        save_current_chat()

if __name__ == "__main__":
    main()