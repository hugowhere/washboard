#!/bin/bash
# Setup script for Washboard

set -e

echo "Setting up Washboard - SSH Video Streaming Tool"
echo "================================================"

# Check for Python 3
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is required but not installed."
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"

# Check for ffmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo "Warning: ffmpeg is not installed."
    echo "Please install ffmpeg:"
    echo "  - Ubuntu/Debian: sudo apt-get install ffmpeg"
    echo "  - macOS: brew install ffmpeg"
    echo "  - Other: https://ffmpeg.org/download.html"
else
    echo "✓ ffmpeg found: $(ffmpeg -version | head -n1)"
fi

# Check for ffplay (part of ffmpeg, for receiving streams)
if ! command -v ffplay &> /dev/null; then
    echo "Note: ffplay not found (needed for receiving streams)"
    echo "Install the full ffmpeg package to get ffplay"
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo ""
    echo "Creating Python virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate

# Install Python dependencies
echo ""
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo "✓ Dependencies installed"

# Make the main script executable
chmod +x washboard.py

echo ""
echo "================================================"
echo "Setup complete!"
echo ""
echo "To use Washboard:"
echo "  1. Activate the virtual environment: source venv/bin/activate"
echo "  2. Run the tool: python washboard.py --help"
echo ""
echo "Quick start:"
echo "  python washboard.py --video /path/to/video.mp4 --host user@remote-host"
echo ""
