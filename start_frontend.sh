#!/bin/bash

# Script to start the frontend server

cd "$(dirname "$0")/frontend/react-app"

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install
fi

# Start the React app
echo "Starting React app on http://localhost:3000"
npm start

