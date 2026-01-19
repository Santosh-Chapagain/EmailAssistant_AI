@echo off
REM Quick launch script for EmailBot Web UI
REM Double-click this file to run the web interface

echo ============================================================
echo             EmailBot Web UI - Starting Server
echo ============================================================
echo.

REM Activate virtual environment
call venv310\Scripts\activate.bat

REM Run the web application
echo Starting Flask server...
echo.
echo Open your browser and go to: http://localhost:5000
echo.
echo Press Ctrl+C to stop the server
echo.

python web_app.py

REM Keep window open if there's an error
if errorlevel 1 (
    echo.
    echo ============================================================
    echo ERROR: Something went wrong!
    echo ============================================================
    pause
)
