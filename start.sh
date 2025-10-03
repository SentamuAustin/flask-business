#!/bin/bash

# Business Management System Startup Script (Linux/Mac)
# This script handles the complete setup and startup process

echo "🏢 Business Management System with WiFi Portal"
echo "========================================================"

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "✅ Python version: $PYTHON_VERSION"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ Error: pip3 is not installed"
    echo "Please install pip3"
    exit 1
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Error installing dependencies"
    exit 1
fi

# Start the application
echo ""
echo "🚀 Starting Business Management System..."
echo "📍 Access URL: http://localhost:5000"
echo "👤 Default Admin Login:"
echo "   Username: Admin"
echo "   Password: Adeline2017#"
echo ""
echo "🔗 WiFi Captive Portal: http://localhost:5000/captive-portal"
echo ""
echo "⚠️  Press Ctrl+C to stop the server"
echo "========================================================"

# Run the application
python3 app.py
