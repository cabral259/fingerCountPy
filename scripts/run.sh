#!/bin/bash

# Finger Counter System - Quick Run Script
# Professional Computer Vision Application

echo "Starting Finger Counter System..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "ERROR: Virtual environment not found. Please run 'python3 install.py' first."
    exit 1
fi

# Activate virtual environment and run
source venv/bin/activate && python3 main.py
