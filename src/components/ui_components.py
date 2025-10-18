"""
UI Components for the Streamlit application
Following Single Responsibility Principle
"""

import streamlit as st
from typing import List, Dict, Any, Callable

class UIComponents:
    """UI Components for the chat application"""
    
    @staticmethod
    def setup_page_config():
        """Configure Streamlit page settings"""
        st.set_page_config(
            page_title="AI Chatbot",
            page_icon="🤖",
            layout="wide",
            initial_sidebar_state="expanded"
        )
    
    @staticmethod
    def setup_custom_css():
        """Setup custom CSS for better UI"""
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
    
    @staticmethod
    def display_chat_history(messages: List[tuple]):
        """Display the chat history with proper formatting"""
        for role, message in messages:
            with st.chat_message(role):
                st.markdown(message)
    
    @staticmethod
    def render_sidebar(
        current_chat_id: str,
        sessions: List[Dict[str, Any]],
        on_new_chat: Callable,
        on_load_chat: Callable,
        on_delete_chat: Callable,
        mcp_status: Dict[str, Any] = None
    ):
        """Render the sidebar with chat history and controls"""
        with st.sidebar:
            st.title("🤖 Chatbot")
            
            # New Chat Button
            if st.button("➕ New Chat", type="primary", use_container_width=True):
                on_new_chat()
            
            st.markdown("---")
            
            # Chat History Section
            st.markdown("### 💬 Chat History")
            
            if sessions:
                for session in sessions:
                    chat_id = session["session_id"]
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        # Highlight current chat
                        if chat_id == current_chat_id:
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
                                on_load_chat(chat_id)
                    
                    with col2:
                        # Delete button for each chat
                        if st.button("🗑️", key=f"delete_{chat_id}", help="Delete this chat"):
                            on_delete_chat(chat_id)
                    
                    # Show last message preview
                    if session.get('last_message'):
                        preview = session['last_message'][:50] + "..." if len(session['last_message']) > 50 else session['last_message']
                        st.caption(f"💬 {preview}")
                    
            else:
                st.info("No chat history yet. Start a conversation!")
            
            st.markdown("---")
            
            # MCP Status Section
            if mcp_status:
                st.markdown("### 🔧 MCP Tools")
                if mcp_status.get("initialized", False):
                    st.success(f"✅ {mcp_status.get('tools_count', 0)} tools available")
                    if mcp_status.get("tool_names"):
                        with st.expander("Available Tools"):
                            for tool_name in mcp_status["tool_names"]:
                                st.text(f"• {tool_name}")
                else:
                    st.warning("⚠️ MCP tools not available")
            
            st.markdown("---")
            st.markdown("### Instructions")
            st.markdown("""
            - Click "New Chat" to start a fresh conversation
            - Click on any chat in history to continue it
            - Use the delete button to remove old chats
            - Chats auto-expire after 7 days
            """)
    
    @staticmethod
    def render_main_interface(
        current_chat_id: str,
        current_title: str,
        messages: List[tuple],
        on_user_input: Callable
    ):
        """Render the main chat interface"""
        # Main chat interface
        st.title("🤖 AI Chatbot")
        
        # Show current chat info
        if current_chat_id:
            st.markdown(f"**Current Chat:** {current_title}")
        
        st.markdown("Ask me anything! I'm here to help.")
        
        # Display chat history
        UIComponents.display_chat_history(messages)
        
        # Chat input
        if prompt := st.chat_input("Type your message here..."):
            on_user_input(prompt)
