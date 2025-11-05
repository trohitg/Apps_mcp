#!/bin/bash
# Start the Python backend server

echo "Starting Workflow Execution Backend..."
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
