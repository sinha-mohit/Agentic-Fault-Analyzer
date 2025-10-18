# Agentic Fault Analyzer

A modern AI chatbot application built with Streamlit, Google Gemini, LangGraph, and Redis for persistent chat history with advanced MCP (Model Context Protocol) integration.

## 🚀 Features

- **AI-Powered Chat**: Powered by Google Gemini 2.0 Flash with intelligent conversation context
- **Persistent Storage**: Redis-based chat history with TTL and session management
- **Advanced Agent**: LangGraph-powered agent with MCP tool integration
- **MCP Integration**: GitHub, Filesystem, and Elasticsearch tools via Model Context Protocol
- **Conversation Context**: Maintains full conversation history and context awareness
- **Session Management**: Multiple chat sessions with auto-expiration
- **Clean UI**: Modern, responsive Streamlit interface
- **Docker Support**: Easy Redis and Elasticsearch MCP deployment
- **Modular Architecture**: Clean, maintainable code following SOLID principles

## 📁 Project Structure

```
agentic-fault-analyzer/
├── src/                    # Main application code
│   ├── __init__.py
│   ├── app.py             # Streamlit application entry point
│   ├── components/        # UI components
│   │   ├── __init__.py
│   │   └── ui_components.py # Streamlit UI rendering
│   ├── controllers/       # Application controllers
│   │   ├── __init__.py
│   │   └── chat_controller.py # Chat interaction controller
│   └── services/          # Business logic services
│       ├── __init__.py
│       ├── llm_service.py    # LLM and agent service
│       ├── chat_service.py # Chat session management
│       ├── session_service.py # Streamlit session state
│       └── mcp_service.py  # MCP client and tools
├── utils/                  # Utility modules
│   ├── __init__.py
│   └── redis_client.py    # Redis chat session manager
├── config/                 # Configuration files
│   ├── __init__.py
│   ├── docker-compose.yml # Redis and Elasticsearch MCP services
│   ├── env.example        # Environment variables template
│   └── settings.py        # Application settings
├── scripts/                # Utility scripts
│   └── start.sh           # Application startup script
├── requirements.txt        # Python dependencies
├── setup.py               # Package setup
├── run.py                 # Main entry point
└── README.md              # This file
```

## 🛠️ Installation & Setup

### Prerequisites

- Python 3.8+
- Docker & Docker Compose
- Google AI API Key

### Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd agentic-fault-analyzer
   ```

2. **Set up environment**
   ```bash
   # Create virtual environment
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```

3. **Configure environment**
   ```bash
   # Copy environment template
   cp config/env.example .env
   
   # Edit .env with your API key
   nano .env
   ```

4. **Start the application**
   ```bash
   # Option 1: Using the startup script
   ./scripts/start.sh
   
   # Option 2: Using the main entry point
   python run.py
   
   # Option 3: Direct Streamlit
   streamlit run src/app.py
   ```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Google AI Configuration
GOOGLE_API_KEY=your_google_api_key_here

# LLM Configuration
LLM_MODEL=gemini-2.0-flash-exp
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2048

# GitHub Configuration (for MCP GitHub tools)
GITHUB_TOKEN=your_github_token_here

# MCP Configuration
MCP_ENABLED=true
MCP_GITHUB_ENABLED=true
MCP_FILESYSTEM_ENABLED=true
MCP_FILESYSTEM_ALLOWED_DIRS=/Users/mohit/Documents/Software-Development/Agentic-Fault-Analyzer
MCP_ELASTICSEARCH_ENABLED=false
ELASTICSEARCH_URL=http://host.docker.internal:9200

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6380
REDIS_DB=0
SESSION_TTL_DAYS=7

# Streamlit Configuration
APP_STREAMLIT_PORT=8501
APP_STREAMLIT_HOST=0.0.0.0
```

### Redis Configuration

The application uses Redis for chat session persistence:

- **Host**: `localhost` (default)
- **Port**: `6380` (default)
- **Database**: `0` (default)
- **TTL**: `7 days` (configurable)

## 🏗️ Architecture

### Core Components

1. **Streamlit App** (`src/app.py`)
   - Main application entry point
   - Orchestrates UI and services

2. **UI Components** (`src/components/ui_components.py`)
   - Streamlit UI rendering
   - Sidebar and chat interface
   - MCP status display

3. **Chat Controller** (`src/controllers/chat_controller.py`)
   - Handles user interactions
   - Manages chat sessions
   - Coordinates between UI and services

4. **LLM Service** (`src/services/llm_service.py`)
   - Google Gemini integration
   - LangGraph agent with MCP tools
   - Conversation context management

5. **MCP Service** (`src/services/mcp_service.py`)
   - Model Context Protocol client
   - GitHub, Filesystem, and Elasticsearch tools
   - Tool discovery and management

6. **Chat Service** (`src/services/chat_service.py`)
   - Chat session persistence
   - Redis integration
   - Session lifecycle management

7. **Session Service** (`src/services/session_service.py`)
   - Streamlit session state
   - Service initialization
   - MCP status tracking

8. **Redis Manager** (`utils/redis_client.py`)
   - Redis connection handling
   - Session persistence
   - TTL management

### Data Flow

```
User Input → Chat Controller → LLM Service → LangGraph Agent
     ↓                              ↑
Redis Storage ← Chat Service ← Session Service ← MCP Tools
```

### MCP Integration Flow

```
User Query → Agent → MCP Service → External Tools (GitHub/FS/ES)
     ↓                              ↑
Response ← LLM Service ← Tool Results ← MCP Client
```

## 🏛️ Modular Architecture & SOLID Principles

### Architecture Overview

The application follows a clean, modular architecture based on SOLID principles:

#### Single Responsibility Principle (SRP)
- **UI Components**: Only handles Streamlit UI rendering
- **Chat Controller**: Only manages chat interactions
- **LLM Service**: Only handles LLM and agent operations
- **MCP Service**: Only manages MCP client and tools
- **Chat Service**: Only manages chat session persistence

#### Open/Closed Principle (OCP)
- **Service Interfaces**: Easy to extend with new services
- **MCP Integration**: New tools can be added without modifying existing code
- **UI Components**: New components can be added without changing existing ones

#### Liskov Substitution Principle (LSP)
- **Service Abstractions**: Services can be replaced with implementations
- **Interface Consistency**: All services follow consistent patterns

#### Interface Segregation Principle (ISP)
- **Focused Interfaces**: Each service has specific, focused responsibilities
- **No Fat Interfaces**: Services don't depend on methods they don't use

#### Dependency Inversion Principle (DIP)
- **Service Dependencies**: High-level modules don't depend on low-level modules
- **Abstraction Layers**: Services depend on abstractions, not concretions

### Module Responsibilities

| Module | Responsibility | Dependencies |
|--------|---------------|--------------|
| `app.py` | Application orchestration | Controllers, Services |
| `ui_components.py` | UI rendering | None (pure UI) |
| `chat_controller.py` | Chat interaction logic | Services |
| `llm_service.py` | LLM and agent operations | MCP Service |
| `mcp_service.py` | MCP client management | External MCP servers |
| `chat_service.py` | Chat persistence | Redis Manager |
| `session_service.py` | Session state management | All services |
| `redis_client.py` | Redis operations | None (pure data) |

## 🔧 Development

### Project Setup

```bash
# Install in development mode
pip install -e .

# Install development dependencies
pip install -e ".[dev]"

# Run linting
flake8 src/ utils/ config/
black src/ utils/ config/

# Run type checking
mypy src/ utils/ config/
```

### Adding New Features

1. **New Services**: Add to `src/services/` directory
2. **New UI Components**: Add to `src/components/` directory
3. **New Controllers**: Add to `src/controllers/` directory
4. **Configuration Changes**: Update `config/settings.py`
5. **Dependencies**: Update `requirements.txt`

### Code Organization

- **Services**: Business logic and external integrations
- **Controllers**: Application flow and user interaction handling
- **Components**: Reusable UI components
- **Utils**: Pure utility functions and data management
- **Config**: Configuration and environment management

## 🐳 Docker Deployment

### Redis Service

```bash
# Start Redis
docker-compose -f config/docker-compose.yml up -d redis

# Check status
docker-compose -f config/docker-compose.yml ps

# View logs
docker-compose -f config/docker-compose.yml logs redis
```

### Full Stack Deployment

```bash
# Start all services
docker-compose -f config/docker-compose.yml up -d

# Stop services
docker-compose -f config/docker-compose.yml down
```

## 📊 Key Features

### Chat Session Management

- **Multiple Sessions**: Create and switch between different chat sessions
- **Persistent Storage**: All conversations saved to Redis
- **Auto-Expiration**: Sessions automatically expire after 7 days (configurable)
- **Session Preview**: See last message in chat history

### AI Integration

- **Google Gemini**: Latest 2.0 Flash model with advanced reasoning
- **LangGraph Agent**: Intelligent agent with tool integration
- **Conversation Context**: Full conversation history and context awareness
- **MCP Tools**: GitHub, Filesystem, and Elasticsearch integration
- **Smart Tool Usage**: Agent intelligently chooses when to use tools vs. built-in knowledge
- **Error Handling**: Graceful fallbacks for API issues

### User Interface

- **Responsive Design**: Works on desktop and mobile
- **Real-time Updates**: Instant message display
- **Session Sidebar**: Easy navigation between chats
- **MCP Status Display**: Shows available tools and their status
- **Clean UI**: Modern, intuitive interface
- **Context Awareness**: Maintains conversation flow and context

## 🧠 Conversation Context & MCP Integration

### Conversation Context

The application features advanced conversation context management:

- **Full History**: Maintains complete conversation history across messages
- **Context Awareness**: Agent understands pronouns and references from previous messages
- **Natural Flow**: Seamless conversation experience without losing context
- **Smart Responses**: Agent can answer follow-up questions that depend on previous context

**Example:**
```
User: "who is dhoni?"
Agent: "MS Dhoni is a legendary Indian cricketer..."

User: "when was he born?"
Agent: "MS Dhoni was born on July 7, 1981..." (remembers "he" refers to Dhoni)
```

### MCP (Model Context Protocol) Integration

The application integrates with external tools through the Model Context Protocol:

#### Available MCP Tools

1. **GitHub Tools** (when `MCP_GITHUB_ENABLED=true`)
   - Repository operations
   - Issue and pull request management
   - Code search and analysis
   - Commit history and branches

2. **Filesystem Tools** (when `MCP_FILESYSTEM_ENABLED=true`)
   - File reading and writing
   - Directory operations
   - File search and analysis
   - Code file operations

3. **Elasticsearch Tools** (when `MCP_ELASTICSEARCH_ENABLED=true`)
   - Document search and indexing
   - Data aggregation and analytics
   - Index management
   - Query operations

#### Smart Tool Usage

The agent intelligently chooses when to use tools:
- **General Knowledge**: Uses built-in knowledge for questions like "who is dhoni?"
- **GitHub Operations**: Uses GitHub tools for repository-related queries
- **File Operations**: Uses filesystem tools for file-related tasks
- **Search Operations**: Uses Elasticsearch tools for data queries

## 🔍 Elasticsearch MCP Server

The application supports Elasticsearch integration through the MCP (Model Context Protocol) server. This allows the AI agent to interact with Elasticsearch clusters for search and data operations.

### Configuration

1. **Enable Elasticsearch MCP** in your `.env` file:
   ```env
   MCP_ELASTICSEARCH_ENABLED=true
   ```

2. **Start the Elasticsearch MCP server**:
   ```bash
   # The server will be automatically started by the start script
   ./scripts/start.sh
   
   # Or manually start with Docker Compose
   docker-compose -f config/docker-compose.yml up -d elasticsearch-mcp
   ```

3. **Configure Elasticsearch connection**:
   - Set `ELASTICSEARCH_URL` in your `.env` file (default: `http://host.docker.internal:9200`)
   - Make sure your Elasticsearch cluster is running and accessible
   - The MCP server will be available at `http://localhost:8089`

### Usage

Once enabled, the AI agent will have access to Elasticsearch tools and can:
- Search documents in Elasticsearch indices
- Create and manage indices
- Perform aggregations and analytics
- Query and filter data

### Docker Compose Services

The application includes the following services:
- **Redis**: Chat history and session storage
- **Elasticsearch MCP**: Elasticsearch integration server

## 🆕 Recent Improvements

### Version 2.0 Features

- ✅ **Conversation Context**: Full conversation history and context awareness
- ✅ **LangGraph Integration**: Advanced agent with tool integration
- ✅ **MCP Protocol**: Model Context Protocol for external tool integration
- ✅ **Modular Architecture**: Clean, maintainable code following SOLID principles
- ✅ **Smart Tool Usage**: Agent intelligently chooses when to use tools
- ✅ **Enhanced UI**: MCP status display and improved user experience
- ✅ **Docker Integration**: Redis and Elasticsearch MCP services
- ✅ **Configuration Management**: Externalized settings and environment variables

### Key Fixes

- 🔧 **Conversation Context**: Fixed agent losing context between messages
- 🔧 **Variable Scope**: Resolved UnboundLocalError in async functions
- 🔧 **Tool Integration**: Improved MCP tool discovery and usage
- 🔧 **Error Handling**: Better fallbacks and error recovery
- 🔧 **Session Management**: Enhanced Redis session persistence

## 🔍 Troubleshooting

### Common Issues

1. **Redis Connection Failed**
   ```bash
   # Check if Redis is running
   docker-compose -f config/docker-compose.yml ps redis
   
   # Restart Redis
   docker-compose -f config/docker-compose.yml restart redis
   ```

2. **Google API Key Error**
   ```bash
   # Check .env file
   cat .env | grep GOOGLE_API_KEY
   
   # Verify API key is valid
   ```

3. **MCP Tools Not Available**
   ```bash
   # Check MCP configuration
   cat .env | grep MCP_
   
   # Verify MCP services are running
   docker-compose -f config/docker-compose.yml ps
   ```

4. **Port Already in Use**
   ```bash
   # Change port in .env
   APP_STREAMLIT_PORT=8502
   ```

5. **Conversation Context Issues**
   ```bash
   # Check if agent is properly initialized
   # Look for "Agent with MCP tools initialized successfully" in logs
   ```

### Logs

```bash
# View application logs
streamlit run src/app.py --logger.level debug

# View Redis logs
docker-compose -f config/docker-compose.yml logs redis

# View Elasticsearch MCP logs
docker-compose -f config/docker-compose.yml logs elasticsearch-mcp
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [Streamlit](https://streamlit.io/) for the web framework
- [LangChain](https://langchain.com/) for LLM integration
- [Google AI](https://ai.google.dev/) for the Gemini model
- [Redis](https://redis.io/) for persistent storage