# Agentic Fault Analyzer

A modern AI chatbot application built with Streamlit, Google Gemini, and Redis for persistent chat history.

## 🚀 Features

- **AI-Powered Chat**: Powered by Google Gemini 2.0 Flash
- **Persistent Storage**: Redis-based chat history with TTL
- **Session Management**: Multiple chat sessions with auto-expiration
- **MCP Integration**: GitHub, Filesystem, and Elasticsearch tools
- **Clean UI**: Modern, responsive Streamlit interface
- **Docker Support**: Easy Redis and Elasticsearch MCP deployment
- **Modular Architecture**: Clean, maintainable code structure

## 📁 Project Structure

```
agentic-fault-analyzer/
├── src/                    # Main application code
│   ├── __init__.py
│   └── app.py             # Streamlit application
├── utils/                  # Utility modules
│   ├── __init__.py
│   └── redis_client.py    # Redis chat session manager
├── config/                 # Configuration files
│   ├── __init__.py
│   ├── docker-compose.yml # Redis service configuration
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
   - Main user interface
   - Chat interaction handling
   - Session state management

2. **Redis Manager** (`utils/redis_client.py`)
   - Chat session persistence
   - TTL management
   - Connection handling

3. **Configuration** (`config/settings.py`)
   - Environment variable management
   - Application settings
   - Validation

4. **Docker Services** (`config/docker-compose.yml`)
   - Redis service definition
   - Health checks
   - Volume persistence

### Data Flow

```
User Input → Streamlit App → Google Gemini → Response
     ↓                              ↑
Redis Storage ← Session Manager ← Chat History
```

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

1. **New utilities**: Add to `utils/` directory
2. **Configuration changes**: Update `config/settings.py`
3. **UI changes**: Modify `src/app.py`
4. **Dependencies**: Update `requirements.txt`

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

- **Google Gemini**: Latest 2.0 Flash model
- **Context Awareness**: Maintains conversation context
- **Error Handling**: Graceful fallbacks for API issues

### User Interface

- **Responsive Design**: Works on desktop and mobile
- **Real-time Updates**: Instant message display
- **Session Sidebar**: Easy navigation between chats
- **Clean UI**: Modern, intuitive interface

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

3. **Port Already in Use**
   ```bash
   # Change port in .env
   APP_STREAMLIT_PORT=8502
   ```

### Logs

```bash
# View application logs
streamlit run src/app.py --logger.level debug

# View Redis logs
docker-compose -f config/docker-compose.yml logs redis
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