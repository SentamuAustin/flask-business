#!/usr/bin/env python3
"""
Business Management System Startup Script

Quick start script for the Business Management System with WiFi Captive Portal.
This script handles dependency checking and application startup.
"""

import sys
import subprocess
import os

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        sys.exit(1)
    print(f"✅ Python version: {sys.version.split()[0]}")

def install_dependencies():
    """Install required dependencies"""
    print("📦 Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError:
        print("❌ Error installing dependencies")
        print("Please run: pip install -r requirements.txt")
        sys.exit(1)

def check_files():
    """Check if required files exist"""
    required_files = ['app.py', 'requirements.txt', 'templates/base.html']
    for file in required_files:
        if not os.path.exists(file):
            print(f"❌ Error: Required file {file} not found")
            sys.exit(1)
    print("✅ All required files found")

def start_application():
    """Start the Flask application"""
    print("🚀 Starting Business Management System...")
    print("📍 Access URL: http://localhost:5000")
    print("👤 Default Admin Login:")
    print("   Username: Admin")
    print("   Password: Adeline2017#")
    print("\n🔗 WiFi Captive Portal: http://localhost:5000/captive-portal")
    print("\n⚠️  Press Ctrl+C to stop the server")
    print("=" * 60)
    
    try:
        # Import and run the Flask app
        import app
    except ImportError as e:
        print(f"❌ Error importing application: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
        sys.exit(0)

def main():
    """Main startup function"""
    print("🏢 Business Management System with WiFi Portal")
    print("=" * 60)
    
    check_python_version()
    check_files()
    
    # Ask user if they want to install dependencies
    install_deps = input("📦 Install/update dependencies? (y/N): ").lower().strip()
    if install_deps in ['y', 'yes']:
        install_dependencies()
    
    print("\n🎯 Starting application...")
    start_application()

if __name__ == "__main__":
    main()
