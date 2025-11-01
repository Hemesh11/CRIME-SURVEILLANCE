# Quick Start Script for Windows PowerShell
# Run this script to set up and run the Smart Surveillance System

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "🧠 Smart Surveillance System - Quick Setup" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
Write-Host "[1/7] Checking Python installation..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "✗ Python not found! Please install Python 3.8+ from python.org" -ForegroundColor Red
    exit 1
}

# Check if virtual environment exists
Write-Host ""
Write-Host "[2/7] Setting up virtual environment..." -ForegroundColor Yellow
if (!(Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Gray
    python -m venv venv
    Write-Host "✓ Virtual environment created" -ForegroundColor Green
} else {
    Write-Host "✓ Virtual environment already exists" -ForegroundColor Green
}

# Activate virtual environment
Write-Host ""
Write-Host "[3/7] Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Virtual environment activated" -ForegroundColor Green
} else {
    Write-Host "⚠ Failed to activate. You may need to run:" -ForegroundColor Yellow
    Write-Host "  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser" -ForegroundColor Gray
}

# Upgrade pip
Write-Host ""
Write-Host "[4/7] Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip --quiet
Write-Host "✓ pip upgraded" -ForegroundColor Green

# Install dependencies
Write-Host ""
Write-Host "[5/7] Installing dependencies..." -ForegroundColor Yellow
Write-Host "⏱️  This may take 10-20 minutes. Please be patient..." -ForegroundColor Gray
pip install -r requirements.txt --quiet
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ All dependencies installed" -ForegroundColor Green
} else {
    Write-Host "⚠ Some dependencies may have failed to install" -ForegroundColor Yellow
}

# Download models
Write-Host ""
Write-Host "[6/7] Downloading AI models..." -ForegroundColor Yellow
python datasets/download_datasets.py
Write-Host "✓ Models downloaded" -ForegroundColor Green

# Configuration check
Write-Host ""
Write-Host "[7/7] Configuration check..." -ForegroundColor Yellow
if (Test-Path "config/config.yaml") {
    Write-Host "✓ Configuration file found" -ForegroundColor Green
    Write-Host ""
    Write-Host "⚠️  IMPORTANT: Edit config/config.yaml to set:" -ForegroundColor Yellow
    Write-Host "   - Your email credentials (for alerts)" -ForegroundColor Gray
    Write-Host "   - Camera source (0 for webcam)" -ForegroundColor Gray
    Write-Host "   - Other preferences" -ForegroundColor Gray
} else {
    Write-Host "✗ Configuration file not found!" -ForegroundColor Red
}

# Final instructions
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "✅ Setup Complete!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "  1. Edit config/config.yaml (set email, camera, etc.)" -ForegroundColor White
Write-Host "  2. Run the system:" -ForegroundColor White
Write-Host "     python main.py --mode demo" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press 'q' in the video window to quit." -ForegroundColor Gray
Write-Host ""
Write-Host "For detailed instructions, see SETUP_GUIDE.md" -ForegroundColor Gray
Write-Host "For troubleshooting, check WHAT_YOU_NEED.md" -ForegroundColor Gray
Write-Host ""

# Ask if user wants to run now
$response = Read-Host "Do you want to run the system now? (y/n)"
if ($response -eq "y" -or $response -eq "Y") {
    Write-Host ""
    Write-Host "Starting Smart Surveillance System..." -ForegroundColor Cyan
    Write-Host "Press Ctrl+C or 'q' in window to stop" -ForegroundColor Gray
    Write-Host ""
    python main.py --mode demo
} else {
    Write-Host ""
    Write-Host "Run manually with: python main.py --mode demo" -ForegroundColor Cyan
}
