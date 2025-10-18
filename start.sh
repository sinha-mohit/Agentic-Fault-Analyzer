#!/bin/bash

# Simple startup script for Agentic Fault Analyzer
# Clean, simple approach with in-memory storage

set -e  # Exit on any error

echo "🚀 Starting Agentic Fault Analyzer..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from example..."
    cp env.example .env
    echo "📝 Please update .env with your actual API keys and configuration"
fi

# Load environment variables
export $(cat .env | grep -v '^#' | xargs)

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Start Redis with Docker Compose
echo "🗄️  Starting Redis with Docker Compose..."
docker-compose up -d redis

# Wait for Redis to be ready
echo "⏳ Waiting for Redis to be ready..."
timeout=30
counter=0
while ! docker-compose exec redis redis-cli ping > /dev/null 2>&1; do
    if [ $counter -eq $timeout ]; then
        echo "❌ Redis failed to start within $timeout seconds"
        exit 1
    fi
    sleep 2
    counter=$((counter + 2))
done

echo "✅ Redis is ready!"

# Start Streamlit application
echo "🌐 Starting Streamlit application..."
echo "📱 Application will be available at: http://localhost:8501"
echo "🗄️  Redis is running at: localhost:6380"
echo ""
echo "Press Ctrl+C to stop the application"

# Start the application
streamlit run app.py --server.port=${APP_STREAMLIT_PORT:-8501} --server.address=${APP_STREAMLIT_HOST:-0.0.0.0}