#!/bin/bash
# Complete startup script for AI Research Copilot

PROJECT_DIR="/home/web-h-053/intership/ai-mcp-project/AI-Research"

echo "╔════════════════════════════════════════╗"
echo "║  AI Research Copilot - Quick Start     ║"
echo "╚════════════════════════════════════════╝"
echo ""

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check Python
if ! command_exists python3; then
    echo "❌ Python 3 not found. Please install Python 3.8+"
    exit 1
fi

# Check Node/npm
if ! command_exists npm; then
    echo "❌ npm not found. Please install Node.js"
    exit 1
fi

echo "✅ Prerequisites checked"
echo ""

# Check .env file
if [ ! -f "$PROJECT_DIR/.env" ]; then
    echo "📝 Creating .env file from template..."
    cp "$PROJECT_DIR/.env.example" "$PROJECT_DIR/.env"
    echo "⚠️  Please update $PROJECT_DIR/.env with your OpenAI API key"
    echo ""
fi

echo "Starting servers in background..."
echo ""

# Start backend
cd "$PROJECT_DIR"
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✅ Virtual environment activated"
else
    echo "⚠️  Virtual environment not found at $PROJECT_DIR/venv"
    echo "   Run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
fi

echo "🚀 Starting backend on http://localhost:8000..."
nohup python run.py > backend.log 2>&1 &
BACKEND_PID=$!
echo "   Backend PID: $BACKEND_PID"

# Wait for backend to start
sleep 3

# Start frontend
cd "$PROJECT_DIR/frontend"
echo "🎨 Starting frontend on http://localhost:3000..."
nohup npm run dev > ../frontend.log 2>&1 &
FRONTEND_PID=$!
echo "   Frontend PID: $FRONTEND_PID"

# Wait for frontend to start
sleep 3

echo ""
echo "╔════════════════════════════════════════╗"
echo "║          🎉 Servers Started!           ║"
echo "╚════════════════════════════════════════╝"
echo ""
echo "📱 Frontend:  http://localhost:3000"
echo "🔧 Backend:   http://localhost:8000"
echo "📚 API Docs:  http://localhost:8000/docs"
echo ""
echo "📋 Logs:"
echo "   Backend:  $PROJECT_DIR/backend.log"
echo "   Frontend: $PROJECT_DIR/frontend.log"
echo ""
echo "🛑 To stop servers:"
echo "   kill $BACKEND_PID $FRONTEND_PID"
echo "   Or run: pkill -f 'python run.py' && pkill -f 'vite'"
echo ""
echo "💡 Tip: Open http://localhost:3000 in your browser"
echo ""
