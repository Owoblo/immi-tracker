#!/bin/bash

# Startup script for backend service on Render
set -e

echo "Starting backend service..."

# Initialize database (migrations and optional data load)
echo "Initializing database..."
python init_db.py

# Start the FastAPI server
echo "Starting FastAPI server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
