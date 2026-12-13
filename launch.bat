@echo off
echo ========================================
echo Student Grade Management System
echo Launching Application...
echo ========================================
echo.

REM Clean old database if it has errors
if exist "data\student_grades.db" (
    echo Cleaning old database...
    del "data\student_grades.db" 2>nul
)

REM Launch application
python main.py

if %errorlevel% neq 0 (
    echo.
    echo ========================================
    echo ERROR: Application failed to start
    echo ========================================
    pause
)
