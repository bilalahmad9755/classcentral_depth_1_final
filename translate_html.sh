#!/bin/bash

echo "HTML to Hindi Translation Script"
echo "================================"
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "Error: Python is not installed"
        echo "Please install Python 3.6+ from https://python.org"
        exit 1
    else
        PYTHON_CMD="python"
    fi
else
    PYTHON_CMD="python3"
fi

# Check Python version
PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | grep -oE '[0-9]+\.[0-9]+' | head -1)
if [ "$(echo "$PYTHON_VERSION < 3.6" | bc -l 2>/dev/null)" = "1" ]; then
    echo "Error: Python 3.6+ is required (found version $PYTHON_VERSION)"
    exit 1
fi

echo "Using Python: $($PYTHON_CMD --version)"

# Check if requirements are installed
echo "Checking dependencies..."
if ! $PYTHON_CMD -c "import googletrans, bs4" 2>/dev/null; then
    echo "Installing required dependencies..."
    if ! $PYTHON_CMD -m pip install -r requirements.txt; then
        echo "Error: Failed to install dependencies"
        exit 1
    fi
fi

echo
echo "Starting translation..."
echo

# Run the translation script
$PYTHON_CMD translate_html_to_hindi_simple.py "$@"

echo
echo "Translation completed!"
