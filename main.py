#!/usr/bin/env python3
"""
Finger Counter System
Professional Computer Vision Application

Entry point for the finger counter system.
"""

import sys
import os
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from finger_counter import main

if __name__ == "__main__":
    main()
