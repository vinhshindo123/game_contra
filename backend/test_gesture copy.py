"""
Test script for gesture recognition with MediaPipe.
Displays webcam feed with hand landmarks and recognized gestures.
Run this file directly to test gesture detection.

Usage:
    python backend/test_gesture.py
"""

import cv2
import mediapipe as mp
import numpy as np
import math
import time
from typing import List, Tuple

# MediaPipe hand landmark indices
WRIST = 0
THUMB_CMC = 1
THUMB_MCP = 2
THUMB_IP = 3
THUMB_TIP = 4
INDEX_MCP = 5
INDEX_PIP = 6
INDEX_DIP = 7
INDEX_TIP = 8
MIDDLE_MCP = 9
MIDDLE_PIP = 10
MIDDLE_DIP = 11
MIDDLE_TIP = 12
RING_MCP = 13
RING_PIP = 14
RING_DIP = 15
RING_TIP = 16
PINKY_MCP = 17
PINKY_PIP = 18
PINKY_DIP = 19
PINKY_TIP = 20


class HandGestureRecognizer:
    """Simple hand gesture recognizer with visual feedback."""
    
    # Thresholds
    FINGER_EXTENDED_THRESHOLD = 0.12
    TILT_THRESHOLD = 20  # Ngưỡng nghiêng 20 độ mới bắt đầu di chuyển/bắn chéo
    
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
            model_complexity=1,
        )
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # Smoothing cho góc nghiêng
        self.prev_tilt = {"left": 0.0, "right": 0.0}
        self.smoothing = 0.6
        
        # Debounce cho jump để tránh nhảy liên tục
        self.last_jump_time = 0
        self.jump_cooldown = 0.3  # 300ms cooldown
    
    def is_finger_extended(self, landmarks, tip_idx, base_idx) -> bool:
        """Check if a finger is extended."""
        tip = landmarks[tip_idx]
        base = landmarks[base_idx]
        dist = math.sqrt((tip.x - base.x)**2 + (tip.y - base.y)**2)
        return dist > self.FINGER_EXTENDED_THRESHOLD
    
    def is_thumb_curled(self, landmarks) -> bool:
        """Check if thumb is curled (inside fist)."""
        thumb_tip = landmarks[THUMB_TIP]
        thumb_ip = landmarks[THUMB_IP]
        index_mcp = landmarks[INDEX_MCP]
        
        # Thumb curled if tip is close to palm or behind index MCP
        dist_to_palm = math.sqrt((thumb_tip.x - index_mcp.x)**2 + (thumb_tip.y - index_mcp.y)**2)
        return dist_to_palm < 0.1
    
    def get_extended_fingers(self, landmarks) -> List[str]:
        """Get list of extended fingers."""
        fingers = []
        
        # Thumb (extended if pointing away from palm)
        thumb_tip = landmarks[THUMB_TIP]
        thumb_mcp = landmarks[THUMB_MCP]
        index_mcp = landmarks[INDEX_MCP]
        
        thumb_dist = math.sqrt((thumb_tip.x - thumb_mcp.x)**2 + (thumb_tip.y - thumb_mcp.y)**2)
        if thumb_dist > self.FINGER_EXTENDED_THRESHOLD and thumb_tip.x > index_mcp.x:
            fingers.append("THUMB")
        
        # Index finger
        if self.is_finger_extended(landmarks, INDEX_TIP, INDEX_MCP):
            fingers.append("INDEX")
        
        # Middle finger
        if self.is_finger_extended(landmarks, MIDDLE_TIP, MIDDLE_MCP):
            fingers.append("MIDDLE")
        
        # Ring finger
        if self.is_finger_extended(landmarks, RING_TIP, RING_MCP):
            fingers.append("RING")
        
        # Pinky finger
        if self.is_finger_extended(landmarks, PINKY_TIP, PINKY_MCP):
            fingers.append("PINKY")
        
        return fingers
    
    def is_fist(self, landmarks) -> bool:
        """
        Check if hand is making a fist.
        A fist has all fingers curled (no extended fingers).
        """
        # Check all fingers are curled
        index_extended = self.is_finger_extended(landmarks, INDEX_TIP, INDEX_MCP)
        middle_extended = self.is_finger_extended(landmarks, MIDDLE_TIP, MIDDLE_MCP)
        ring_extended = self.is_finger_extended(landmarks, RING_TIP, RING_MCP)
        pinky_extended = self.is_finger_extended(landmarks, PINKY_TIP, PINKY_MCP)
        
        # Thumb should be curled as well (close to palm)
        thumb_curled = self.is_thumb_curled(landmarks)
        
        # Fist if all fingers are curled
        return (not index_extended and not middle_extended and 
                not ring_extended and not pinky_extended and thumb_curled)
    
    def calculate_wrist_tilt(self, landmarks) -> float:
        """
        Calculate wrist tilt angle based on forearm direction.
        Uses wrist and middle finger MCP to determine hand tilt.
        
        Returns:
            angle in degrees: negative = tilted left, positive = tilted right
            Range: -90 to 90
        """
        wrist = landmarks[WRIST]
        middle_mcp = landmarks[MIDDLE_MCP]
        
        # Vector from wrist to middle finger base
        dx = middle_mcp.x - wrist.x
        dy = middle_mcp.y - wrist.y
        
        # Calculate angle (atan2 gives -π to π)
        angle_rad = math.atan2(dy, dx)
        angle_deg = math.degrees(angle_rad)
        
        # Adjust: when hand is upright, angle is about -90 degrees
        # We want: 0° = upright, negative = tilted left, positive = tilted right
        tilt = angle_deg + 90
        
        # Clamp to -90 to 90
        return max(-90.0, min(90.0, tilt))
    
    def get_move_direction_from_tilt(self, tilt_angle: float) -> float:
        """
        Get movement direction from wrist tilt angle (LEFT HAND).
        
        Args:
            tilt_angle: Tilt angle in degrees (-90 to 90)
                       0° = upright, negative = left, positive = right
            
        Returns:
            -1.0 to 1.0, negative = move left, positive = move right
        """
        # Deadzone: -20° to 20° = no movement
        if abs(tilt_angle) < self.TILT_THRESHOLD:
            return 0.0
        
        # Map tilt angle to movement speed
        speed = min(1.0, (abs(tilt_angle) - self.TILT_THRESHOLD) / (90 - self.TILT_THRESHOLD))
        
        if tilt_angle < 0:
            return -speed  # Move left
        else:
            return speed   # Move right
    
    def get_shoot_direction_from_tilt(self, tilt_angle: float) -> Tuple[float, str]:
        """
        Get shoot direction from wrist tilt angle (RIGHT HAND).
        
        Args:
            tilt_angle: Tilt angle in degrees (-90 to 90)
                       0° = straight, negative = up, positive = down
            
        Returns:
            (angle_degrees, direction_name)
        """
        # Deadzone: -15° to 15° = straight
        if abs(tilt_angle) < 15:
            return 0.0, "STRAIGHT →"
        
        if tilt_angle < 0:
            # Tilt left = shoot up
            angle = max(-90, tilt_angle)
            return angle, f"UP ({int(abs(angle))}° ↖"
        else:
            # Tilt right = shoot down
            angle = min(90, tilt_angle)
            return angle, f"DOWN ({int(angle)}° ↘"
    
    def classify_gesture(self, landmarks, hand_side: str) -> Tuple[str, float, float, float, float]:
        """
        Classify hand gesture.
        Returns: (gesture_name, confidence, tilt_angle, move_direction, shoot_angle)
        """
        # Calculate wrist tilt angle
        raw_tilt = self.calculate_wrist_tilt(landmarks)
        
        # Smooth tilt angle
        smoothed_tilt = self.prev_tilt[hand_side] * self.smoothing + raw_tilt * (1 - self.smoothing)
        self.prev_tilt[hand_side] = smoothed_tilt
        
        # Check for FIST first (nắm đấm)
        if self.is_fist(landmarks):
            if hand_side == "left":
                return "FIST_UP", 0.95, smoothed_tilt, 0.0, 0.0  # Jump cho tay trái
            else:
                # Right hand fist = shoot with direction
                shoot_angle, _ = self.get_shoot_direction_from_tilt(smoothed_tilt)
                return "TRIGGER_PULL", 0.95, smoothed_tilt, 0.0, shoot_angle
        
        # Get extended fingers (not fist)
        extended = self.get_extended_fingers(landmarks)
        extended_count = len(extended)
        
        # Số 1 (chỉ ngón trỏ) - only index finger extended
        if extended == ["INDEX"] or (len(extended) == 1 and "INDEX" in extended):
            return "ONE_FINGER", 0.9, smoothed_tilt, 0.0, 0.0  # Switch to weapon 1
        
        # Số 2 (ngón trỏ + giữa) - index and middle extended
        if set(extended) == {"INDEX", "MIDDLE"}:
            return "TWO_FINGERS", 0.9, smoothed_tilt, 0.0, 0.0  # Switch to weapon 2
        
        # OPEN_HAND (xòe tay) - 3 or more fingers extended
        if extended_count >= 3:
            move_dir = self.get_move_direction_from_tilt(smoothed_tilt)
            return "OPEN_HAND", 0.85, smoothed_tilt, move_dir, 0.0
        
        # Số 3 (ba ngón) - also treat as open hand
        if extended_count >= 3:
            move_dir = self.get_move_direction_from_tilt(smoothed_tilt)
            return "OPEN_HAND", 0.80, smoothed_tilt, move_dir, 0.0
        
        return "UNKNOWN", 0.3, 0.0, 0.0, 0.0
    
    def get_hand_status_text(self, landmarks, hand_side: str) -> Tuple[str, str, float, float]:
        """Get detailed status text for display."""
        gesture, conf, tilt, move_dir, shoot_angle = self.classify_gesture(landmarks, hand_side)
        
        # Build status
        status = f"{hand_side.upper()}: {gesture}"
        
        if hand_side == "left":
            if gesture == "OPEN_HAND":
                if move_dir < 0:
                    status += f" → MOVE LEFT ({abs(move_dir)*100:.0f}%) [tilt:{int(tilt)}°]"
                elif move_dir > 0:
                    status += f" → MOVE RIGHT ({move_dir*100:.0f}%) [tilt:{int(tilt)}°]"
                else:
                    status += f" → STOP [tilt:{int(tilt)}°]"
            elif gesture == "FIST_UP":
                status += f" → JUMP! [tilt:{int(tilt)}°]"
        
        elif hand_side == "right":
            if gesture == "TRIGGER_PULL":
                if shoot_angle < -15:
                    status += f" → SHOOT UP ({int(abs(shoot_angle))}°) [tilt:{int(tilt)}°]"
                elif shoot_angle > 15:
                    status += f" → SHOOT DOWN ({int(shoot_angle)}°) [tilt:{int(tilt)}°]"
                else:
                    status += f" → SHOOT STRAIGHT [tilt:{int(tilt)}°]"
            elif gesture == "ONE_FINGER":
                status += f" → WEAPON 1 [tilt:{int(tilt)}°]"
            elif gesture == "TWO_FINGERS":
                status += f" → WEAPON 2 [tilt:{int(tilt)}°]"
        
        return status, "", move_dir, shoot_angle
    
    def draw_tilt_indicator(self, frame, wrist_x, wrist_y, tilt_angle, move_dir, shoot_angle, hand_side):
        """Draw wrist tilt indicator on frame."""
        h, w = frame.shape[:2]
        
        # Draw angle arc
        center_x = wrist_x
        center_y = wrist_y + 40
        radius = 50
        
        # Draw background arc
        cv2.ellipse(frame, (center_x, center_y), (radius, radius), 0, -90, 90, (50, 50, 50), 2)
        cv2.ellipse(frame, (center_x, center_y), (radius, radius), 0, 90, 270, (50, 50, 50), 2)
        
        # Draw current tilt
        start_angle = -90
        end_angle = tilt_angle
        if end_angle > 0:
            cv2.ellipse(frame, (center_x, center_y), (radius, radius), 0, start_angle, start_angle + end_angle, (0, 255, 0), 3)
        else:
            cv2.ellipse(frame, (center_x, center_y), (radius, radius), 0, start_angle + end_angle, start_angle, (0, 255, 0), 3)
        
        # Draw center line
        cv2.line(frame, (center_x - 5, center_y), (center_x + 5, center_y), (255, 255, 255), 1)
        cv2.line(frame, (center_x, center_y - 5), (center_x, center_y + 5), (255, 255, 255), 1)
        
        if hand_side == "left":
            # Draw movement direction arrow
            if move_dir < 0:
                cv2.arrowedLine(frame, (center_x, center_y), (center_x - 40, center_y), (0, 255, 0), 3)
                cv2.putText(frame, "MOVE LEFT", (center_x - 80, center_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
            elif move_dir > 0:
                cv2.arrowedLine(frame, (center_x, center_y), (center_x + 40, center_y), (0, 255, 0), 3)
                cv2.putText(frame, "MOVE RIGHT", (center_x + 20, center_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
        
        elif hand_side == "right":
            # Draw shoot direction arrow
            if shoot_angle < -15:
                cv2.arrowedLine(frame, (center_x, center_y), (center_x, center_y - 40), (0, 0, 255), 3)
                cv2.putText(frame, "SHOOT UP", (center_x - 30, center_y - 50), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
            elif shoot_angle > 15:
                cv2.arrowedLine(frame, (center_x, center_y), (center_x, center_y + 40), (0, 0, 255), 3)
                cv2.putText(frame, "SHOOT DOWN", (center_x - 35, center_y + 55), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
            else:
                cv2.arrowedLine(frame, (center_x, center_y), (center_x + 40, center_y), (0, 0, 255), 3)
                cv2.putText(frame, "SHOOT", (center_x + 20, center_y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
        
        # Draw angle text
        cv2.putText(frame, f"{int(tilt_angle)}°", (center_x - 15, center_y + 15), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)
    
    def process_frame(self, frame):
        """Process a frame and draw annotations."""
        # Convert BGR to RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(frame_rgb)
        
        # Get frame dimensions
        h, w, _ = frame.shape
        
        # Status text lines
        status_lines = []
        
        # Draw landmarks and classify
        if results.multi_hand_landmarks:
            for hand_idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
                # Get hand side
                hand_side = "unknown"
                if results.multi_handedness and hand_idx < len(results.multi_handedness):
                    hand_side = results.multi_handedness[hand_idx].classification[0].label.lower()
                
                # Convert landmarks to list
                landmarks = [lm for lm in hand_landmarks.landmark]
                
                # Classify gesture
                gesture, conf, tilt, move_dir, shoot_angle = self.classify_gesture(landmarks, hand_side)
                status, fingers, move_dir, shoot_angle = self.get_hand_status_text(landmarks, hand_side)
                status_lines.append(status)
                
                # Draw landmarks
                self.mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS,
                    self.mp_drawing_styles.get_default_hand_landmarks_style(),
                    self.mp_drawing_styles.get_default_hand_connections_style(),
                )
                
                # Get wrist position
                wrist = hand_landmarks.landmark[WRIST]
                wx, wy = int(wrist.x * w), int(wrist.y * h)
                
                # Draw gesture text
                color = (0, 255, 0) if hand_side == "left" else (0, 0, 255)
                
                # Highlight FIST_UP with bigger text
                if gesture == "FIST_UP":
                    cv2.putText(frame, f"{gesture}", (wx - 40, wy - 40),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 3)
                    cv2.putText(frame, "JUMP!", (wx - 35, wy - 15),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
                else:
                    cv2.putText(frame, f"{gesture}", (wx - 30, wy - 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2)
                
                cv2.putText(frame, f"conf:{conf:.2f}", (wx - 30, wy - 15),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.35, color, 1)
                
                # Draw tilt indicator
                self.draw_tilt_indicator(frame, wx, wy, tilt, move_dir, shoot_angle, hand_side)
                
                # Draw aim line for right hand shooting
                if hand_side == "right" and gesture == "TRIGGER_PULL":
                    # Draw shooting direction line
                    if shoot_angle < -15:
                        # Up
                        end_x, end_y = wx, wy - 80
                        cv2.line(frame, (wx, wy), (end_x, end_y), (0, 0, 255), 3)
                        cv2.circle(frame, (end_x, end_y), 8, (0, 0, 255), -1)
                        cv2.putText(frame, "TARGET UP", (end_x - 30, end_y - 10), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
                    elif shoot_angle > 15:
                        # Down
                        end_x, end_y = wx, wy + 80
                        cv2.line(frame, (wx, wy), (end_x, end_y), (0, 0, 255), 3)
                        cv2.circle(frame, (end_x, end_y), 8, (0, 0, 255), -1)
                        cv2.putText(frame, "TARGET DOWN", (end_x - 35, end_y + 15), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
                    else:
                        # Straight
                        end_x, end_y = wx + 80, wy
                        cv2.line(frame, (wx, wy), (end_x, end_y), (0, 0, 255), 3)
                        cv2.circle(frame, (end_x, end_y), 8, (0, 0, 255), -1)
                        cv2.putText(frame, "TARGET", (end_x + 5, end_y - 5), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
        
        # Add status panel
        cv2.rectangle(frame, (10, 10), (500, 40 + len(status_lines) * 25), (0, 0, 0), -1)
        cv2.rectangle(frame, (10, 10), (500, 40 + len(status_lines) * 25), (255, 255, 255), 1)
        
        cv2.putText(frame, "GESTURE RECOGNITION TEST", (15, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
        
        for i, line in enumerate(status_lines):
            color = (0, 255, 0) if "LEFT" in line else (0, 0, 255) if "RIGHT" in line else (255, 255, 255)
            cv2.putText(frame, line, (15, 55 + i * 25),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
        
        if not status_lines:
            cv2.putText(frame, "No hand detected", (15, 55),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 100), 1)
        
        # Add instruction panel
        cv2.rectangle(frame, (w - 330, 10), (w - 10, 200), (0, 0, 0), -1)
        cv2.rectangle(frame, (w - 330, 10), (w - 10, 200), (255, 255, 255), 1)
        
        instructions = [
            "CONTROLS:",
            "LEFT HAND:",
            "  Xoe tay + nghien trai -> Move Left",
            "  Xoe tay + nghien phai -> Move Right",
            "  NAM DAM -> JUMP!",
            "RIGHT HAND:",
            "  NAM DAM + de thang -> Shoot Straight",
            "  NAM DAM + nghien trai -> Shoot UP",
            "  NAM DAM + nghien phai -> Shoot DOWN",
            "  So 1 (1 ngon) -> Weapon 1",
            "  So 2 (2 ngon) -> Weapon 2",
            "",
            "Tilt threshold: 20 deg"
        ]
        
        for i, line in enumerate(instructions):
            if "LEFT" in line:
                color = (0, 255, 0)
            elif "RIGHT" in line:
                color = (0, 0, 255)
            elif "NAM DAM" in line:
                color = (0, 255, 255)
            elif "Tilt" in line:
                color = (255, 255, 0)
            else:
                color = (150, 150, 150)
            cv2.putText(frame, line, (w - 320, 30 + i * 13),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.32, color, 1)
        
        return frame
    
    def release(self):
        """Release resources."""
        self.hands.close()


def main():
    """Main function to run gesture test."""
    print("=" * 60)
    print("GESTURE RECOGNITION TEST - WRIST TILT CONTROL")
    print("=" * 60)
    print("\nInstructions:")
    print("  - Press 'q' or ESC to quit")
    print("  - Press 'r' to reset smoothing")
    print("\nLEFT HAND:")
    print("  - Xòe bàn tay + NGHIÊNG TRÁI → Di chuyển trái")
    print("  - Xòe bàn tay + NGHIÊNG PHẢI → Di chuyển phải")
    print("  - NẮM ĐẤM → NHẢY (JUMP)!")
    print("\nRIGHT HAND:")
    print("  - Nắm đấm + ĐỂ THẲNG → Bắn thẳng")
    print("  - Nắm đấm + NGHIÊNG TRÁI → Bắn LÊN")
    print("  - Nắm đấm + NGHIÊNG PHẢI → Bắn XUỐNG")
    print("  - Giơ số 1 (ngón trỏ) → Switch to Weapon 1")
    print("  - Giơ số 2 (ngón trỏ+giữa) → Switch to Weapon 2")
    print("\n" + "=" * 60)
    
    # Initialize camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Cannot open camera")
        return
    
    # Set camera properties
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)
    
    # Initialize recognizer
    recognizer = HandGestureRecognizer()
    
    fps = 0
    frame_count = 0
    start_time = time.time()
    
    print("\nCamera opened. Starting detection...")
    print("Hãy NẮM ĐẤM TAY TRÁI để nhảy!\n")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame")
            break
        
        # Flip horizontally for mirror effect
        frame = cv2.flip(frame, 1)
        
        # Process frame
        frame = recognizer.process_frame(frame)
        
        # Calculate FPS
        frame_count += 1
        if time.time() - start_time >= 1.0:
            fps = frame_count
            frame_count = 0
            start_time = time.time()
        
        # Draw FPS
        cv2.putText(frame, f"FPS: {fps}", (15, 85),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        
        # Show frame
        cv2.imshow("Gesture Recognition Test - CONTRA (Wrist Tilt Control)", frame)
        
        # Handle key presses
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == 27:  # q or ESC
            break
        elif key == ord('r'):
            recognizer.prev_tilt = {"left": 0.0, "right": 0.0}
            print("Reset smoothing")
    
    # Cleanup
    recognizer.release()
    cap.release()
    cv2.destroyAllWindows()
    print("\nTest completed.")


if __name__ == "__main__":
    main()