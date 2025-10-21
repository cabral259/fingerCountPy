#!/usr/bin/env python3
"""
Finger Counter System - Installation Script
Professional Computer Vision Application
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"[INFO] {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"[SUCCESS] {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Error during {description}: {e}")
        print(f"Command output: {e.stdout}")
        print(f"Command error: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 7):
        print("[ERROR] Python 3.7 or higher is required")
        sys.exit(1)
    print(f"[SUCCESS] Python {sys.version_info.major}.{sys.version_info.minor} detected")

def create_virtual_environment():
    """Create virtual environment if it doesn't exist"""
    venv_path = Path("venv")
    if not venv_path.exists():
        return run_command("python3 -m venv venv", "Creating virtual environment")
    else:
        print("[SUCCESS] Virtual environment already exists")
        return True

def install_dependencies():
    """Install required dependencies"""
    return run_command("venv/bin/pip install -r requirements.txt", "Installing dependencies")

def check_camera():
    """Check camera availability"""
    print("[INFO] Checking camera availability...")
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("[SUCCESS] Camera is available and accessible")
            cap.release()
            return True
        else:
            print("[ERROR] Camera is not accessible")
            return False
    except ImportError:
        print("[WARNING] OpenCV not installed yet, will check after installation")
        return True

def main():
    """Main installation process"""
    print("Finger Counter System - Installation")
    print("=" * 50)
    
    # Check Python version
    check_python_version()
    
    # Create virtual environment
    if not create_virtual_environment():
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Check camera
    if not check_camera():
        print("[WARNING] Camera check failed. Please ensure camera is connected and permissions are granted.")
    
    print("\n[SUCCESS] Installation completed successfully!")
    print("\nTo run the system:")
    print("  python main.py")
    print("\nOr activate virtual environment manually:")
    print("  source venv/bin/activate")
    print("  python main.py")

if __name__ == "__main__":
    main()
