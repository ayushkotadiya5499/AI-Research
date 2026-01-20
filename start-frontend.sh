#!/bin/bash
# Start Frontend Server

cd /home/web-h-053/intership/ai-mcp-project/AI-Research/frontend

echo "🎨 Starting AI Research Copilot Frontend..."
echo ""

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install
fi

echo ""
echo "Starting frontend on http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop"
echo ""

npm run dev
