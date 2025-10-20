"""
Configuration settings for Finger Counter System
"""

# Camera settings
CAMERA_INDEX = 0
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720

# MediaPipe settings
HAND_DETECTION_CONFIDENCE = 0.7
HAND_TRACKING_CONFIDENCE = 0.5
MAX_NUM_HANDS = 1

# Countdown settings
COUNTDOWN_DURATION = 3  # seconds

# Display settings
WINDOW_TITLE = "Finger Counter System"
RESULT_BOX_COLOR = (0, 255, 0)  # Green
TEXT_COLOR = (255, 255, 255)    # White
COUNTDOWN_COLOR = (0, 255, 255) # Yellow

# Control keys
QUIT_KEY = ord('q')
RESTART_KEY = ord('r')
