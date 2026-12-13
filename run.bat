@echo off
echo ========================================
echo Student Grade Management System
echo ========================================
echo.
echo Checking Python installation...
python --version
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.11 or higher from python.org
    pause
    exit /b 1
)
echo.
echo ========================================
echo Starting application...
echo ========================================
echo.
python main.py
if %errorlevel% neq 0 (
    echo.
    echo ========================================
    echo ERROR: Application failed to start
    echo ========================================
    echo.
    echo Possible issues:
    echo 1. Dependencies not installed - Run: pip install -r requirements.txt
    echo 2. Virtual environment not activated
    echo.
    echo To install dependencies:
    echo   python -m venv venv
    echo   venv\Scripts\activate
    echo   pip install -r requirements.txt
    echo.
    pause
    exit /b 1
)
