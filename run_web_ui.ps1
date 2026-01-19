# Quick Launch Script for EmailBot Web UI
# Run this with: .\run_web_ui.ps1

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "         EmailBot Web UI - Starting Server" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\venv310\Scripts\Activate.ps1

# Run the web application
Write-Host "Starting Flask server..." -ForegroundColor Green
Write-Host ""
Write-Host "🌐 Open your browser and go to: http://localhost:5000" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

python web_app.py
