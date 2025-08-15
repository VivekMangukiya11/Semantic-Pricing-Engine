#!/bin/bash

# Smart Semantic Pricing Engine - Startup Script
# This script initializes the database and starts the application

set -e

echo "🚀 Starting Smart Semantic Pricing Engine..."

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
until python -c "
import sys
sys.path.append('.')
from app.database import engine
from sqlalchemy import text
try:
    with engine.connect() as conn:
        conn.execute(text('SELECT 1'))
    print('Database is ready!')
except:
    sys.exit(1)
"
do
    echo "Database not ready yet, waiting..."
    sleep 2
done

# Initialize database and create tables (non-interactive for Docker)
echo "🗄️ Initializing database..."
python setup_docker.py

# Start the application
echo "🌐 Starting FastAPI application..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
