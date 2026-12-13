# Student Grade Management System - Setup and Run Script
# PowerShell version

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Student Grade Management System" -ForegroundColor Cyan
Write-Host "Setup and Launch Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
Write-Host "[1/5] Checking Python installation..." -ForegroundColor Yellow

$pythonCmd = $null
if (Get-Command python -ErrorAction SilentlyContinue) {
    $pythonCmd = "python"
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
    $pythonCmd = "py"
} else {
    Write-Host "ERROR: Python not found!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please install Python 3.11 or higher:" -ForegroundColor Yellow
    Write-Host "1. Go to: https://www.python.org/downloads/" -ForegroundColor White
    Write-Host "2. Download Python 3.11 or 3.12" -ForegroundColor White
    Write-Host "3. During installation, CHECK 'Add Python to PATH'" -ForegroundColor White
    Write-Host "4. After installation, restart PowerShell" -ForegroundColor White
    Write-Host "5. Run this script again" -ForegroundColor White
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

$pythonVersion = & $pythonCmd --version
Write-Host "✓ Found: $pythonVersion" -ForegroundColor Green
Write-Host ""

# Check/Create virtual environment
Write-Host "[2/5] Setting up virtual environment..." -ForegroundColor Yellow

if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor White
    & $pythonCmd -m venv venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "ERROR: Failed to create virtual environment" -ForegroundColor Red
        Read-Host "Press Enter to exit"
        exit 1
    }
    Write-Host "✓ Virtual environment created" -ForegroundColor Green
} else {
    Write-Host "✓ Virtual environment already exists" -ForegroundColor Green
}
Write-Host ""

# Activate virtual environment
Write-Host "[3/5] Activating virtual environment..." -ForegroundColor Yellow

$activateScript = ".\venv\Scripts\Activate.ps1"
if (Test-Path $activateScript) {
    # Try to activate
    try {
        & $activateScript
        Write-Host "✓ Virtual environment activated" -ForegroundColor Green
    } catch {
        Write-Host "Warning: Could not activate virtual environment" -ForegroundColor Yellow
        Write-Host "Continuing with system Python..." -ForegroundColor Yellow
    }
} else {
    Write-Host "Warning: Activation script not found" -ForegroundColor Yellow
    Write-Host "Using system Python..." -ForegroundColor Yellow
}
Write-Host ""

# Install dependencies
Write-Host "[4/5] Installing dependencies..." -ForegroundColor Yellow
Write-Host "This may take a few minutes..." -ForegroundColor White

$pipCmd = ".\venv\Scripts\pip.exe"
if (-not (Test-Path $pipCmd)) {
    $pipCmd = "pip"
}

Write-Host "Upgrading pip..." -ForegroundColor White
& $pipCmd install --upgrade pip --quiet

Write-Host "Installing required packages..." -ForegroundColor White
& $pipCmd install -r requirements.txt

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Failed to install dependencies" -ForegroundColor Red
    Write-Host ""
    Write-Host "Try manually:" -ForegroundColor Yellow
    Write-Host "  .\venv\Scripts\Activate.ps1" -ForegroundColor White
    Write-Host "  pip install -r requirements.txt" -ForegroundColor White
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "✓ Dependencies installed successfully" -ForegroundColor Green
Write-Host ""

# Run application
Write-Host "[5/5] Starting application..." -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$pythonExe = ".\venv\Scripts\python.exe"
if (-not (Test-Path $pythonExe)) {
    $pythonExe = $pythonCmd
}

& $pythonExe main.py

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "Application exited with errors" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "Check the logs directory for error details" -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
}
