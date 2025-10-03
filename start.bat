@echo off
REM Business Management System Startup Script (Windows)
REM This script handles the complete setup and startup process

echo 🏢 Business Management System with WiFi Portal
echo ========================================================

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Error: Python is not installed
    echo Please install Python 3.8 or higher
    pause
    exit /b 1
)

REM Display Python version
for /f "tokens=2" %%i in ('python --version 2^>^&1') do echo ✅ Python version: %%i

REM Check if pip is installed
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Error: pip is not installed
    echo Please install pip
    pause
    exit /b 1
)

REM Install dependencies
echo 📦 Installing dependencies...
pip install -r requirements.txt

if %errorlevel% equ 0 (
    echo ✅ Dependencies installed successfully
) else (
    echo ❌ Error installing dependencies
    pause
    exit /b 1
)

REM Start the application
echo.
echo 🚀 Starting Business Management System...
echo 📍 Access URL: http://localhost:5000
echo 👤 Default Admin Login:
echo    Username: Admin
echo    Password: Adeline2017#
echo.
echo 🔗 WiFi Captive Portal: http://localhost:5000/captive-portal
echo.
echo ⚠️  Press Ctrl+C to stop the server
echo ========================================================

REM Run the application
python app.py

pause