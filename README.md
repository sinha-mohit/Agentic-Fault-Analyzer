# Agentic Fault Analyzer

A production-ready Streamlit chatbot application with Google Gemini integration and Redis persistence for chat history and LangGraph checkpointing.

## 🚀 Features

- **Google Gemini Integration**: Powered by Google's latest Gemini 2.0 Flash model
- **Redis Persistence**: Chat history and LangGraph checkpointing stored in Redis
- **Real-time Streaming**: LangGraph agent with streaming responses
- **Clean UI**: Modern, responsive interface
- **Session Management**: Multiple chat sessions with easy switching
- **TTL Support**: Automatic session expiration (configurable)
- **Docker Integration**: Redis server via Docker Compose
- **Error Handling**: Comprehensive error handling and logging

## 🏗️ Architecture

### Redis-Powered Architecture

- **Redis Storage**: Persistent chat history and LangGraph checkpointing
- **Docker Compose**: Redis server with health checks and data persistence
- **TTL Management**: Automatic session expiration with configurable timeouts
- **LangGraph Agent**: Advanced AI agent with Redis checkpointing
- **Google Gemini**: Latest Google AI model integration

## 📁 Project Structure

```
├── app.py                    # Main Streamlit application
├── redis_manager.py          # Redis connection management
├── docker-compose.yml        # Redis service configuration
├── requirements.txt          # Python dependencies
├── start.sh                  # Startup script with Redis
├── README.md                 # Documentation
└── env.example               # Environment template
```

## 🛠️ Setup & Installation

### Prerequisites

- Python 3.8+
- Docker & Docker Compose
- Google API Key (for Gemini)

### Quick Start

1. **Clone and setup**:
   ```bash
   git clone <repository>
   cd Agentic-Fault-Analyzer
   ```

2. **Configure environment**:
   ```bash
   cp env.example .env
   # Edit .env with your Google API key
   ```

3. **Start the application**:
   ```bash
   ./start.sh
   ```

### Manual Setup

1. **Create virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   streamlit run streamlit.py
   ```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GOOGLE_API_KEY` | Google API key | Required |
| `REDIS_HOST` | Redis host | `localhost` |
| `REDIS_PORT` | Redis port | `6379` |
| `REDIS_DB` | Redis database | `0` |
| `SESSION_TTL_DAYS` | Session expiration (days) | `7` |
| `APP_STREAMLIT_PORT` | Streamlit port | `8501` |
| `APP_STREAMLIT_HOST` | Streamlit host | `0.0.0.0` |

## 🎯 Key Features

### Chat Management
- **Multiple Sessions**: Create and manage multiple chat sessions
- **Session Switching**: Easy switching between different conversations
- **Session Deletion**: Remove old or unwanted chat sessions
- **Auto-Save**: Automatic saving of chat progress
- **Persistent Storage**: All sessions stored in Redis with TTL
- **Cross-Restart Persistence**: Sessions survive app restarts

### AI Capabilities
- **Streaming Responses**: Real-time response generation
- **Error Handling**: Graceful error handling and recovery
- **Loading States**: User-friendly loading indicators
- **Context Awareness**: Maintains conversation context

### User Experience
- **Clean Interface**: Modern, intuitive design
- **Responsive Layout**: Works on different screen sizes
- **Fast Performance**: Redis storage with optimized queries
- **Easy Navigation**: Simple sidebar navigation
- **Persistent Sessions**: No data loss on app restart

## 🚀 Usage

1. **Start a New Chat**: Click "New Chat" to begin a fresh conversation
2. **Continue Previous Chat**: Click on any chat in the sidebar to resume
3. **Delete Chats**: Use the delete button to remove unwanted chats
4. **Chat Interface**: Type your message and get AI responses

## 🔒 Security Features

- **Environment Variables**: Secure API key management
- **Input Validation**: Safe user input handling
- **Error Handling**: No sensitive information leakage

## 📊 Performance

- **Redis Storage**: Fast, persistent access to chat history
- **Streaming Responses**: Real-time AI responses
- **Efficient State Management**: Optimized Redis queries
- **TTL Management**: Automatic cleanup of old sessions
- **Docker Integration**: Containerized Redis for easy deployment

## 🧪 Testing

The application includes:
- Comprehensive error handling
- Logging for debugging
- Input validation
- Graceful failure recovery

## 📝 Development

### Adding Features
- Extend chat functionality in `streamlit.py`
- Add new UI components in the main function
- Implement additional AI capabilities

### Customization
- Modify the AI prompt in the agent initialization
- Customize the UI styling in the CSS section
- Add new session management features

## 🤝 Contributing

1. Follow clean code principles
2. Add comprehensive error handling
3. Include logging for debugging
4. Test thoroughly before submitting

## 📄 License

This project follows clean, simple design principles for easy maintenance and extension.