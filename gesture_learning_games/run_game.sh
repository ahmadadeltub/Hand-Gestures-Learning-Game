#!/bin/bash
# Quick Start Script for Gesture-Based Word Matching Game
# This script helps you set up and run the game quickly

echo "=========================================="
echo "  Gesture-Based Word Matching Game"
echo "  Quick Start Setup"
echo "=========================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null
then
    echo "❌ Python 3 is not installed. Please install Python 3.9 or higher."
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"
echo ""

# Check if pip is installed
if ! command -v pip3 &> /dev/null
then
    echo "❌ pip3 is not installed. Please install pip."
    exit 1
fi

echo "✅ pip3 found"
echo ""

# Install dependencies
echo "📦 Installing required packages..."
echo ""
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ All packages installed successfully!"
    echo ""
else
    echo ""
    echo "❌ Failed to install packages. Please check your internet connection."
    exit 1
fi

# Check if images exist, if not generate them
if [ ! -f "assets/images/car.png" ]; then
    echo "🎨 Generating placeholder images..."
    python3 generate_images.py
    echo ""
fi

echo "=========================================="
echo "  Setup Complete!"
echo "=========================================="
echo ""
echo "🚀 Starting the game..."
echo ""
echo "Controls:"
echo "  - Use PINCH gesture (thumb + index) to grab cards"
echo "  - Press 'R' to reset"
echo "  - Press 'Q' to quit"
echo ""
echo "=========================================="
echo ""

# Run the game
python3 main.py
