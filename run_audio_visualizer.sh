#!/bin/bash
# Audio Visualizer Setup and Execution Script
# This script verifies Python, pip, and all required packages, then runs the audio visualizer

# Set the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo ""
echo "===================================================="
echo "Audio Visualizer - Setup and Execution"
echo "===================================================="
echo ""

# Check if Python is installed
echo "[1/5] Checking if Python is installed..."
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python3 is not installed"
    echo "Please install Python3 using your package manager:"
    echo "  Ubuntu/Debian: sudo apt-get install python3 python3-pip python3-venv"
    echo "  Fedora: sudo dnf install python3 python3-pip"
    echo "  CentOS: sudo yum install python3 python3-pip"
    exit 1
fi
PYTHON_VERSION=$(python3 --version)
echo "  Found: $PYTHON_VERSION"

# Check if pip is installed
echo ""
echo "[2/5] Checking if pip is installed..."
if ! command -v pip3 &> /dev/null; then
    echo "ERROR: pip3 is not installed"
    echo "Please install pip3 using your package manager:"
    echo "  Ubuntu/Debian: sudo apt-get install python3-pip"
    echo "  Fedora: sudo dnf install python3-pip"
    echo "  CentOS: sudo yum install python3-pip"
    exit 1
fi
PIP_VERSION=$(pip3 --version)
echo "  Found: $PIP_VERSION"

# Check if venv module is available
echo ""
echo "[3/5] Checking virtual environment module..."
if ! python3 -m venv --help &> /dev/null; then
    echo "ERROR: venv module is not available"
    echo "Please install python3-venv:"
    echo "  Ubuntu/Debian: sudo apt-get install python3-venv"
    echo "  Fedora: sudo dnf install python3-venv"
    echo "  CentOS: sudo yum install python3-venv"
    exit 1
fi
echo "  venv module available"

# Check if venv exists, if not create it
echo ""
echo "[4/5] Checking virtual environment..."
if [ ! -d "venv" ]; then
    echo "  Creating virtual environment..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "ERROR: Failed to create virtual environment"
        exit 1
    fi
    echo "  Virtual environment created successfully"
else
    echo "  Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "[5/5] Activating virtual environment and installing packages..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to activate virtual environment"
    exit 1
fi

# Install required packages
echo "  Installing: sounddevice, numpy"
pip install --upgrade pip > /dev/null 2>&1
pip install sounddevice numpy
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install required packages"
    exit 1
fi
echo "  Packages installed successfully"

# Verify packages are installed
echo ""
echo "===================================================="
echo "Verifying installation..."
echo "===================================================="
echo ""

python3 -c "import sounddevice; print('  sounddevice: OK')" || (echo "ERROR: sounddevice import failed"; exit 1)
python3 -c "import numpy; print('  numpy: OK')" || (echo "ERROR: numpy import failed"; exit 1)

echo ""
echo "===================================================="
echo "All dependencies verified! Starting Audio Visualizer..."
echo "===================================================="
echo ""
echo "Press Ctrl+C to stop the visualizer"
echo ""

# Run the audio visualizer
python3 audio_visualizer.py
