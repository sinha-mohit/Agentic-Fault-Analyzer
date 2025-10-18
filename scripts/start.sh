#!/bin/bash

# Agentic Fault Analyzer - Startup Script
# This script sets up the environment and starts the application

set -e  # Exit on any error

echo "🚀 Starting Agentic Fault Analyzer..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}$1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    print_status "📦 Creating virtual environment..."
    python3 -m venv venv
    print_success "Virtual environment created"
fi

# Activate virtual environment
print_status "🔧 Activating virtual environment..."
source venv/bin/activate

# Check if .env file exists
if [ ! -f ".env" ]; then
    print_warning "⚠️  .env file not found. Creating from template..."
    if [ -f "config/env.example" ]; then
        cp config/env.example .env
        print_warning "Please edit .env file with your API keys before continuing"
        print_warning "Required: GOOGLE_API_KEY"
        exit 1
    else
        print_error "config/env.example not found. Please create .env file manually"
        exit 1
    fi
fi

# Install dependencies
print_status "📥 Installing dependencies..."
pip install -r requirements.txt

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    print_error "Docker is not running. Please start Docker first."
    exit 1
fi

# Start Redis with Docker Compose
print_status "🗄️  Starting Redis with Docker Compose..."
docker-compose -f config/docker-compose.yml up -d redis

# Wait for Redis to be ready
print_status "⏳ Waiting for Redis to be ready..."
timeout=30
counter=0
while ! docker-compose -f config/docker-compose.yml exec redis redis-cli ping > /dev/null 2>&1; do
    if [ $counter -eq $timeout ]; then
        print_error "Redis failed to start within $timeout seconds"
        exit 1
    fi
    sleep 2
    counter=$((counter + 2))
done

print_success "Redis is ready!"

# Start Elasticsearch MCP server (if enabled)
if [ "${MCP_ELASTICSEARCH_ENABLED:-false}" = "true" ]; then
    print_status "🔍 Starting Elasticsearch MCP server..."
    docker-compose -f config/docker-compose.yml up -d elasticsearch-mcp
    
    # Wait for Elasticsearch MCP to be ready
    print_status "⏳ Waiting for Elasticsearch MCP to be ready..."
    timeout=30
    counter=0
    while ! curl -f http://localhost:8089/mcp > /dev/null 2>&1; do
        if [ $counter -eq $timeout ]; then
            print_warning "Elasticsearch MCP failed to start within $timeout seconds (continuing anyway)"
            break
        fi
        sleep 2
        counter=$((counter + 2))
    done
    
    if [ $counter -lt $timeout ]; then
        print_success "Elasticsearch MCP is ready!"
    fi
else
    print_status "🔍 Elasticsearch MCP server disabled (set MCP_ELASTICSEARCH_ENABLED=true to enable)"
fi

# Start Streamlit application
print_status "🌐 Starting Streamlit application..."
print_success "Application will be available at: http://localhost:${APP_STREAMLIT_PORT:-8501}"
print_success "Redis is running at: localhost:${REDIS_PORT:-6380}"
echo ""
print_status "Press Ctrl+C to stop the application"

# Start the application
streamlit run src/app.py --server.port=${APP_STREAMLIT_PORT:-8501} --server.address=${APP_STREAMLIT_HOST:-0.0.0.0}