import cv2
import mediapipe as mp
import time
import math
import sys
import os
from pathlib import Path

# Add config directory to path
config_path = str(Path(__file__).parent.parent / "config")
if config_path not in sys.path:
    sys.path.insert(0, config_path)

try:
    from settings import *
except ImportError:
    # Fallback values if settings import fails
    CAMERA_INDEX = 0
    CAMERA_WIDTH = 1280
    CAMERA_HEIGHT = 720
    HAND_DETECTION_CONFIDENCE = 0.7
    HAND_TRACKING_CONFIDENCE = 0.5
    MAX_NUM_HANDS = 1
    COUNTDOWN_DURATION = 3
    WINDOW_TITLE = "Finger Counter System"
    RESULT_BOX_COLOR = (0, 255, 0)
    TEXT_COLOR = (255, 255, 255)
    COUNTDOWN_COLOR = (0, 255, 255)
    QUIT_KEY = ord('q')
    RESTART_KEY = ord('r')

class FingerCounter:
    def __init__(self):
        # Initialize MediaPipe hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=MAX_NUM_HANDS,
            min_detection_confidence=HAND_DETECTION_CONFIDENCE,
            min_tracking_confidence=HAND_TRACKING_CONFIDENCE
        )
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Initialize camera
        self.cap = cv2.VideoCapture(CAMERA_INDEX)
        
        # Check if camera is available
        if not self.cap.isOpened():
            raise Exception("Camera not available. Please check camera permissions and make sure no other application is using the camera.")
        
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)
        
        # Countdown variables
        self.countdown_active = True
        self.countdown_start = None
        self.countdown_duration = COUNTDOWN_DURATION
        self.detection_started = False
        
        # Finger counting variables
        self.finger_count = 0
        self.last_count = 0
        
    def calculate_distance(self, point1, point2):
        """Calculate distance between two points"""
        return math.sqrt((point1.x - point2.x)**2 + (point1.y - point2.y)**2)
    
    def is_finger_up(self, landmarks, finger_tip, finger_pip, finger_mcp):
        """Check if a finger is extended"""
        # Get the actual coordinates
        tip = landmarks[finger_tip]
        pip = landmarks[finger_pip]
        mcp = landmarks[finger_mcp]
        
        # Check if finger is extended (tip is higher than PIP joint)
        return tip.y < pip.y
    
    def count_fingers(self, landmarks):
        """Count the number of extended fingers"""
        if not landmarks:
            return 0
            
        finger_count = 0
        
        # Thumb (different logic due to its orientation)
        if landmarks[4].x > landmarks[3].x:  # Thumb tip is to the right of PIP for right hand
            finger_count += 1
        
        # Index finger
        if self.is_finger_up(landmarks, 8, 6, 5):
            finger_count += 1
            
        # Middle finger
        if self.is_finger_up(landmarks, 12, 10, 9):
            finger_count += 1
            
        # Ring finger
        if self.is_finger_up(landmarks, 16, 14, 13):
            finger_count += 1
            
        # Pinky finger
        if self.is_finger_up(landmarks, 20, 18, 17):
            finger_count += 1
            
        return finger_count
    
    def draw_countdown(self, frame, time_left):
        """Draw countdown timer on frame"""
        height, width = frame.shape[:2]
        
        # Draw semi-transparent overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (width, height), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)
        
        # Draw countdown text
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 8
        color = COUNTDOWN_COLOR
        thickness = 8
        
        text = str(int(time_left) + 1)
        text_size = cv2.getTextSize(text, font, font_scale, thickness)[0]
        text_x = (width - text_size[0]) // 2
        text_y = (height + text_size[1]) // 2
        
        cv2.putText(frame, text, (text_x, text_y), font, font_scale, color, thickness)
        
        # Draw instruction text
        instruction = "Get ready to show your fingers!"
        instruction_size = cv2.getTextSize(instruction, font, 1, 2)[0]
        instruction_x = (width - instruction_size[0]) // 2
        instruction_y = text_y + 100
        
        cv2.putText(frame, instruction, (instruction_x, instruction_y), font, 1, color, 2)
    
    def draw_detection_result(self, frame, finger_count):
        """Draw detection result on frame"""
        height, width = frame.shape[:2]
        
        # Draw result background
        cv2.rectangle(frame, (50, 50), (400, 150), (0, 0, 0), -1)
        cv2.rectangle(frame, (50, 50), (400, 150), RESULT_BOX_COLOR, 3)
        
        # Draw finger count
        font = cv2.FONT_HERSHEY_SIMPLEX
        result_text = f"Fingers: {finger_count}"
        cv2.putText(frame, result_text, (70, 100), font, 1.5, RESULT_BOX_COLOR, 3)
        
        # Draw instruction
        instruction = "Press 'q' to quit, 'r' to restart"
        cv2.putText(frame, instruction, (70, 130), font, 0.7, TEXT_COLOR, 2)
    
    def run(self):
        """Main application loop"""
        print("Starting Finger Counter System...")
        print("Instructions:")
        print("- Wait for the 3-second countdown")
        print("- Show your hand to the camera")
        print("- Press 'q' to quit")
        print("- Press 'r' to restart countdown")
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Handle countdown phase
            if self.countdown_active:
                if self.countdown_start is None:
                    self.countdown_start = time.time()
                
                elapsed = time.time() - self.countdown_start
                time_left = self.countdown_duration - elapsed
                
                if time_left > 0:
                    self.draw_countdown(frame, time_left)
                else:
                    # Countdown finished
                    self.countdown_active = False
                    self.detection_started = True
                    print("Countdown finished! Start showing your fingers...")
            
            # Handle detection phase
            elif self.detection_started:
                # Convert BGR to RGB for MediaPipe
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Process the frame
                results = self.hands.process(rgb_frame)
                
                # Draw hand landmarks and count fingers
                if results.multi_hand_landmarks:
                    for hand_landmarks in results.multi_hand_landmarks:
                        # Draw hand landmarks
                        self.mp_drawing.draw_landmarks(
                            frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
                        
                        # Count fingers
                        self.finger_count = self.count_fingers(hand_landmarks.landmark)
                        self.last_count = self.finger_count
                
                # Draw detection result
                self.draw_detection_result(frame, self.last_count)
            
            # Display the frame
            cv2.imshow(WINDOW_TITLE, frame)
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            if key == QUIT_KEY:
                break
            elif key == RESTART_KEY:
                # Restart countdown
                self.countdown_active = True
                self.countdown_start = None
                self.detection_started = False
                self.finger_count = 0
                self.last_count = 0
                print("Restarting countdown...")
        
        # Cleanup
        self.cap.release()
        cv2.destroyAllWindows()
        print("Finger Counter System closed.")

def main():
    """Main function to run the finger counter system"""
    try:
        print("Initializing Finger Counter System...")
        finger_counter = FingerCounter()
        finger_counter.run()
    except KeyboardInterrupt:
        print("\nSystem interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"System Error: {e}")
        print("Please ensure camera is connected and permissions are granted.")
        sys.exit(1)

if __name__ == "__main__":
    main()
