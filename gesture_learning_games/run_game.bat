@echo off
REM Quick Start Script for Gesture-Based Word Matching Game (Windows)
REM This script helps you set up and run the game quickly

echo ==========================================
echo   Gesture-Based Word Matching Game
echo   Quick Start Setup
echo ==========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python 3 is not installed. Please install Python 3.9 or higher.
    pause
    exit /b 1
)

echo Python found
python --version
echo.

REM Install dependencies
echo Installing required packages...
echo.
pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo.
    echo ERROR: Failed to install packages. Please check your internet connection.
    pause
    exit /b 1
)

echo.
echo All packages installed successfully!
echo.

REM Check if images exist, if not generate them
if not exist "assets\images\car.png" (
    echo Generating placeholder images...
    python generate_images.py
    echo.
)

echo ==========================================
echo   Setup Complete!
echo ==========================================
echo.
echo Starting the game...
echo.
echo Controls:
echo   - Use PINCH gesture (thumb + index) to grab cards
echo   - Press 'R' to reset
echo   - Press 'Q' to quit
echo.
echo ==========================================
echo.

REM Run the game
python main.py

pause
