#!/bin/bash

# Setup script for HRV Analysis Agent

echo "=========================================="
echo "HRV Analysis Agent - Setup"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python3 --version

if [ $? -ne 0 ]; then
    echo "❌ Error: Python 3 not found. Please install Python 3.11 or higher."
    exit 1
fi

echo "✓ Python found"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ -d "venv" ]; then
    echo "Virtual environment already exists. Skipping..."
else
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi

echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

echo "✓ Virtual environment activated"
echo ""

# Install dependencies
echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "❌ Error installing dependencies"
    exit 1
fi

echo "✓ Dependencies installed"
echo ""

# Create directories
echo "Creating directories..."
mkdir -p outputs
mkdir -p results
mkdir -p temp
mkdir -p test_outputs

echo "✓ Directories created"
echo ""

echo "=========================================="
echo "✓ Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  1. Activate virtual environment:"
echo "     source venv/bin/activate"
echo ""
echo "  2. Test the agent:"
echo "     python test_agent.py export.zip"
echo ""
echo "  3. Run analysis:"
echo "     python run_analysis.py export.zip"
echo ""
echo "  4. Start API server:"
echo "     python -m uvicorn hrv_agent.api.main:app --reload"
echo ""
