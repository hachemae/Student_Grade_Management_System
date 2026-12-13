@echo off
echo ========================================
echo Student Grade Management System
echo Installation and Launch Script
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.11 or higher from https://www.python.org/downloads/
    echo.
    echo After installation, restart this script.
    pause
    exit /b 1
)

echo [1/4] Python detected
python --version
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo [2/4] Creating virtual environment...
    python -m venv venv
    if %errorlevel% neq 0 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo Virtual environment created successfully
) else (
    echo [2/4] Virtual environment already exists
)
echo.

echo [3/4] Activating virtual environment and installing dependencies...
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)

echo Installing required packages (this may take a few minutes)...
pip install --upgrade pip
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: Failed to install dependencies
    echo.
    echo Try manually:
    echo   venv\Scripts\activate
    echo   pip install -r requirements.txt
    pause
    exit /b 1
)
echo.

echo [4/4] Starting application...
echo ========================================
echo.
python main.py
if %errorlevel% neq 0 (
    echo.
    echo ========================================
    echo Application exited with error code %errorlevel%
    echo Check the logs for details
    echo ========================================
    pause
)
