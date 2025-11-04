#!/bin/bash

echo "╔═══════════════════════════════════════════════╗"
echo "║       WebMonitor - $20/Day Generator          ║"
echo "╚═══════════════════════════════════════════════╝"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3 first."
    exit 1
fi

echo "✅ Python 3 found"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -r requirements.txt -q

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  No .env file found. Creating from template..."
    cp .env.example .env
    echo "📝 Please edit .env file with your configuration"
    echo "   Then run this script again."
    exit 0
fi

echo "✅ Environment configured"
echo ""
echo "🚀 Starting WebMonitor..."
echo "📊 Dashboard: http://localhost:5000"
echo "💰 Your path to $20/day starts now!"
echo ""
echo "Press Ctrl+C to stop the server"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Run the application
python3 app.py
