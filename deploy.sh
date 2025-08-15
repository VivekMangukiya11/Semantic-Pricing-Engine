#!/bin/bash

# Smart Semantic Pricing Engine - Deployment Script
# This script makes it easy to deploy the API with Docker

set -e

echo "🚀 Smart Semantic Pricing Engine - Deployment Script"
echo "=================================================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✅ Docker and Docker Compose are available"

# Stop any existing containers
echo "🛑 Stopping any existing containers..."
docker-compose down 2>/dev/null || true

# Remove old volumes if requested
if [ "$1" = "--reset" ]; then
    echo "🗑️ Removing old data (reset mode)..."
    docker-compose down -v 2>/dev/null || true
fi

# Build and start the application
echo "🔨 Building and starting the application..."
docker-compose up --build -d

echo ""
echo "⏳ Waiting for the application to start..."
echo "This may take 1-2 minutes for the first run..."

# Wait for the application to be ready
max_attempts=30
attempt=0

while [ $attempt -lt $max_attempts ]; do
    if curl -f http://localhost:8000/api/v1/health/live >/dev/null 2>&1; then
        echo ""
        echo "✅ Application is ready!"
        echo ""
        echo "🌐 API Endpoints:"
        echo "   - API Base URL: http://localhost:8000"
        echo "   - Interactive Docs: http://localhost:8000/docs"
        echo "   - Health Check: http://localhost:8000/api/v1/health/live"
        echo ""
        echo "📋 Quick Test Commands:"
        echo "   # Search for materials"
        echo "   curl 'http://localhost:8000/api/v1/materials/search?query=waterproof%20tile%20adhesive&limit=3'"
        echo ""
        echo "   # Check health"
        echo "   curl http://localhost:8000/api/v1/health/live"
        echo ""
        echo "🎉 Deployment completed successfully!"
        exit 0
    fi
    
    attempt=$((attempt + 1))
    echo "   Waiting... (attempt $attempt/$max_attempts)"
    sleep 10
done

echo ""
echo "❌ Application failed to start within the expected time."
echo "Check the logs with: docker-compose logs app"
exit 1
