"""
Gesture recognition module for CONTRA game.
Provides real-time gesture detection from webcam stream.
"""

import cv2
import mediapipe as mp
import numpy as np
import math
import base64
import time
import threading
from typing import Optional, Tuple, List, Dict, Any
from dataclasses import dataclass, asdict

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

_release_lock = threading.Lock()
_released = False


@dataclass
class GestureResult:
    """Gesture recognition result."""
    success: bool
    timestamp: float
    left_hand: Optional[Dict[str, Any]]
    right_hand: Optional[Dict[str, Any]]
    error: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class HandData:
    """Hand gesture data."""
    detected: bool
    side: str  # 'left' or 'right'
    gesture: str
    confidence: float
    tilt_angle: float
    action: str
    action_value: Optional[float] = None
    action_detail: Optional[str] = None


class FrameGestureRecognizer:
    """
    Gesture recognizer for CONTRA game.
    Processes frames and returns JSON-ready results.
    """
    
    # Thresholds
    FINGER_EXTENDED_THRESHOLD = 0.12
    TILT_THRESHOLD = 20  # Degrees
    SHOOT_TILT_THRESHOLD = 15  # Degrees for shooting
    
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
            model_complexity=1,
        )
        
        # Smoothing for tilt angles
        self.prev_tilt = {"left": 0.0, "right": 0.0}
        self.smoothing = 0.6
        
        # Debounce for jump
        self.last_jump_time = 0
        self.jump_cooldown = 0.3
        
        # FPS calculation
        self.fps = 0
        self._frame_count = 0
        self._last_fps_time = time.time()
        
        # Camera instance
        self.cap = None
        self.is_streaming = False
        self.stream_thread = None
        self.current_frame = None
        self.last_result = None
        
        # Calibration offset for move detection
        self.calibration_offset = 0.0
    
    def is_finger_extended(self, landmarks, tip_idx, base_idx) -> bool:
        """Check if a finger is extended."""
        tip = landmarks[tip_idx]
        base = landmarks[base_idx]
        dist = math.sqrt((tip.x - base.x)**2 + (tip.y - base.y)**2)
        return dist > self.FINGER_EXTENDED_THRESHOLD
    
    def is_thumb_curled(self, landmarks) -> bool:
        """Check if thumb is curled (inside fist)."""
        thumb_tip = landmarks[THUMB_TIP]
        index_mcp = landmarks[INDEX_MCP]
        dist_to_palm = math.sqrt((thumb_tip.x - index_mcp.x)**2 + (thumb_tip.y - index_mcp.y)**2)
        return dist_to_palm < 0.1
    
    def get_extended_fingers(self, landmarks) -> List[str]:
        """Get list of extended fingers."""
        fingers = []
        
        # Thumb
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
        """Check if hand is making a fist."""
        index_extended = self.is_finger_extended(landmarks, INDEX_TIP, INDEX_MCP)
        middle_extended = self.is_finger_extended(landmarks, MIDDLE_TIP, MIDDLE_MCP)
        ring_extended = self.is_finger_extended(landmarks, RING_TIP, RING_MCP)
        pinky_extended = self.is_finger_extended(landmarks, PINKY_TIP, PINKY_MCP)
        thumb_curled = self.is_thumb_curled(landmarks)
        
        return (not index_extended and not middle_extended and 
                not ring_extended and not pinky_extended and thumb_curled)
    
    def calculate_wrist_tilt(self, landmarks) -> float:
        """Calculate wrist tilt angle in degrees."""
        wrist = landmarks[WRIST]
        middle_mcp = landmarks[MIDDLE_MCP]
        
        dx = middle_mcp.x - wrist.x
        dy = middle_mcp.y - wrist.y
        
        angle_rad = math.atan2(dy, dx)
        angle_deg = math.degrees(angle_rad)
        
        # Convert: 0° = upright
        tilt = angle_deg + 90
        return max(-90.0, min(90.0, tilt))
    
    def get_move_direction(self, tilt_angle: float) -> Tuple[float, str]:
        """
        Get movement direction from left hand tilt.
        Returns: (speed, direction_name)
        """
        # Apply calibration offset
        adjusted_tilt = tilt_angle + (self.calibration_offset * 90)
        adjusted_tilt = max(-90.0, min(90.0, adjusted_tilt))
        
        if abs(adjusted_tilt) < self.TILT_THRESHOLD:
            return 0.0, "STOP"
        
        speed = min(1.0, (abs(adjusted_tilt) - self.TILT_THRESHOLD) / (90 - self.TILT_THRESHOLD))
        
        if adjusted_tilt < 0:
            return -speed, "MOVE_LEFT"
        else:
            return speed, "MOVE_RIGHT"
    
    def get_shoot_direction(self, tilt_angle: float) -> Tuple[float, str]:
        """
        Get shoot direction from right hand tilt.
        Returns: (angle_degrees, direction_name)
        """
        if abs(tilt_angle) < self.SHOOT_TILT_THRESHOLD:
            return 0.0, "SHOOT_STRAIGHT"
        
        if tilt_angle < 0:
            return tilt_angle, "SHOOT_UP"
        else:
            return tilt_angle, "SHOOT_DOWN"
    
    def get_weapon_switch(self, landmarks) -> Optional[str]:
        """Get weapon switch command from right hand fingers."""
        extended = self.get_extended_fingers(landmarks)
        
        # One finger (index only)
        if extended == ["INDEX"] or (len(extended) == 1 and "INDEX" in extended):
            return "SWITCH_WEAPON_1"
        
        # Two fingers (index + middle)
        if set(extended) == {"INDEX", "MIDDLE"}:
            return "SWITCH_WEAPON_2"
        
        return None
    
    def classify_gesture(self, landmarks, hand_side: str) -> HandData:
        """
        Classify hand gesture and return HandData.
        """
        # Calculate smoothed tilt angle
        raw_tilt = self.calculate_wrist_tilt(landmarks)
        smoothed_tilt = self.prev_tilt[hand_side] * self.smoothing + raw_tilt * (1 - self.smoothing)
        self.prev_tilt[hand_side] = smoothed_tilt
        
        # Check for FIST
        if self.is_fist(landmarks):
            if hand_side == "left":
                # Check jump cooldown
                current_time = time.time()
                if current_time - self.last_jump_time >= self.jump_cooldown:
                    self.last_jump_time = current_time
                    return HandData(
                        detected=True,
                        side=hand_side,
                        gesture="FIST",
                        confidence=0.95,
                        tilt_angle=smoothed_tilt,
                        action="JUMP",
                        action_detail="Jump!"
                    )
                else:
                    return HandData(
                        detected=True,
                        side=hand_side,
                        gesture="FIST",
                        confidence=0.95,
                        tilt_angle=smoothed_tilt,
                        action="JUMP_COOLDOWN",
                        action_detail="Wait..."
                    )
            else:
                # Right hand fist - shoot
                shoot_angle, shoot_dir = self.get_shoot_direction(smoothed_tilt)
                return HandData(
                    detected=True,
                    side=hand_side,
                    gesture="FIST",
                    confidence=0.95,
                    tilt_angle=smoothed_tilt,
                    action=shoot_dir,
                    action_value=shoot_angle,
                    action_detail=f"Shoot angle: {int(shoot_angle)}°"
                )
        
        # Check for weapon switch (right hand only)
        if hand_side == "right":
            weapon_action = self.get_weapon_switch(landmarks)
            if weapon_action:
                return HandData(
                    detected=True,
                    side=hand_side,
                    gesture="FINGERS",
                    confidence=0.9,
                    tilt_angle=smoothed_tilt,
                    action=weapon_action,
                    action_detail="Switch weapon"
                )
        
        # Check for OPEN_HAND movement (left hand)
        extended_fingers = self.get_extended_fingers(landmarks)
        if len(extended_fingers) >= 3 or hand_side == "left":
            if hand_side == "left":
                move_speed, move_dir = self.get_move_direction(smoothed_tilt)
                return HandData(
                    detected=True,
                    side=hand_side,
                    gesture="OPEN_HAND",
                    confidence=0.85,
                    tilt_angle=smoothed_tilt,
                    action=move_dir,
                    action_value=abs(move_speed),
                    action_detail=f"Speed: {abs(move_speed)*100:.0f}%"
                )
        
        # Default - hand detected but no specific action
        return HandData(
            detected=True,
            side=hand_side,
            gesture="HAND_DETECTED",
            confidence=0.7,
            tilt_angle=smoothed_tilt,
            action="IDLE",
            action_detail="No action"
        )
    
    def process_frame(self, frame: np.ndarray) -> GestureResult:
        """
        Process a single frame and return gesture recognition result.
        """
        timestamp = time.time()
        
        # Update FPS
        self._frame_count += 1
        if timestamp - self._last_fps_time >= 1.0:
            self.fps = self._frame_count
            self._frame_count = 0
            self._last_fps_time = timestamp
        
        try:
            # Convert BGR to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.hands.process(frame_rgb)
            
            left_hand = None
            right_hand = None
            
            if results.multi_hand_landmarks:
                for hand_idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
                    # Get hand side
                    hand_side = "unknown"
                    if results.multi_handedness and hand_idx < len(results.multi_handedness):
                        hand_side = results.multi_handedness[hand_idx].classification[0].label.lower()
                    
                    # Convert landmarks to list
                    landmarks = [lm for lm in hand_landmarks.landmark]
                    
                    # Classify gesture
                    hand_data = self.classify_gesture(landmarks, hand_side)
                    
                    if hand_side == "left":
                        left_hand = {
                            "detected": True,
                            "gesture": hand_data.gesture,
                            "confidence": hand_data.confidence,
                            "tilt_angle": round(hand_data.tilt_angle, 1),
                            "action": hand_data.action,
                            "action_value": hand_data.action_value,
                            "action_detail": hand_data.action_detail
                        }
                    elif hand_side == "right":
                        right_hand = {
                            "detected": True,
                            "gesture": hand_data.gesture,
                            "confidence": hand_data.confidence,
                            "tilt_angle": round(hand_data.tilt_angle, 1),
                            "action": hand_data.action,
                            "action_value": hand_data.action_value,
                            "action_detail": hand_data.action_detail
                        }
            
            result = GestureResult(
                success=True,
                timestamp=timestamp,
                left_hand=left_hand,
                right_hand=right_hand
            )
            
            self.last_result = result
            return result
            
        except Exception as e:
            return GestureResult(
                success=False,
                timestamp=timestamp,
                left_hand=None,
                right_hand=None,
                error=str(e)
            )
    
    def process_base64_frame(self, base64_string: str) -> Optional[GestureResult]:
        """
        Process a base64 encoded frame from frontend.
        """
        try:
            # Remove data URL prefix if present
            if ',' in base64_string:
                base64_string = base64_string.split(',')[1]
            
            # Decode base64 to image
            img_data = base64.b64decode(base64_string)
            nparr = np.frombuffer(img_data, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if frame is None:
                return None
            
            # Process frame
            return self.process_frame(frame)
            
        except Exception as e:
            print(f"Error processing base64 frame: {e}")
            return None
    
    def result_to_dict(self, result: GestureResult) -> Dict[str, Any]:
        """Convert GestureResult to dictionary for JSON response."""
        return {
            "success": result.success,
            "timestamp": result.timestamp,
            "fps": self.fps,
            "left_hand": result.left_hand,
            "right_hand": result.right_hand,
            "error": result.error
        }
    
    def start_webcam(self, camera_id: int = 0) -> Tuple[bool, str]:
        """Start webcam for streaming."""
        if self.is_streaming:
            return False, "Webcam already streaming"
        
        self.cap = cv2.VideoCapture(camera_id)
        if not self.cap.isOpened():
            return False, f"Cannot open camera {camera_id}"
        
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        self.is_streaming = True
        self.stream_thread = threading.Thread(target=self._stream_loop, daemon=True)
        self.stream_thread.start()
        
        return True, f"Webcam {camera_id} started"
    
    def stop_webcam(self) -> Tuple[bool, str]:
        """Stop webcam streaming."""
        self.is_streaming = False
        
        if self.stream_thread and self.stream_thread.is_alive():
            self.stream_thread.join(timeout=2.0)
        
        if self.cap:
            self.cap.release()
            self.cap = None
        
        return True, "Webcam stopped"
    
    def _stream_loop(self):
        """Internal loop for webcam streaming."""
        while self.is_streaming and self.cap:
            ret, frame = self.cap.read()
            if not ret:
                print("Failed to grab frame")
                break
            
            # Flip horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            self.current_frame = frame
            
            # Process frame for gesture detection
            result = self.process_frame(frame)
            self.last_result = result
            
            # Small delay to prevent CPU overuse
            time.sleep(0.01)
    
    def get_latest_result(self) -> Optional[Dict[str, Any]]:
        """Get the latest gesture recognition result."""
        if self.last_result:
            return self.result_to_dict(self.last_result)
        return None
    
    def get_latest_frame_base64(self) -> Optional[str]:
        """Get the latest frame as base64 string."""
        if self.current_frame is None:
            return None
        
        _, buffer = cv2.imencode('.jpg', self.current_frame, [cv2.IMWRITE_JPEG_QUALITY, 70])
        return base64.b64encode(buffer).decode('utf-8')
    
    def release(self):
        """Release all resources."""
        self.stop_webcam()
        self.hands.close()


# Global recognizer instance
_recognizer: Optional[FrameGestureRecognizer] = None


def get_recognizer() -> FrameGestureRecognizer:
    """Get or create global recognizer instance."""
    global _recognizer
    if _recognizer is None:
        _recognizer = FrameGestureRecognizer()
    return _recognizer


def release_recognizer():
    """Release global recognizer instance - chỉ release một lần."""
    global _recognizer, _released
    
    with _release_lock:
        if _released:
            return  # Đã release rồi
        
        if _recognizer:
            try:
                # Dừng webcam trước khi release
                if _recognizer.is_streaming:
                    _recognizer.stop_webcam()
                
                # Đợi một chút để các luồng kết thúc
                time.sleep(0.1)
                
                # Close hands
                _recognizer.hands.close()
                _recognizer = None
                _released = True
                print("Recognizer released successfully")
            except Exception as e:
                print(f"Error releasing recognizer: {e}")

def main():
    """
    Main function to test gesture recognition from webcam.
    Opens a window showing the camera feed with gesture information overlay.
    Press 'q' to quit.
    """
    print("=" * 60)
    print("GESTURE RECOGNITION TEST")
    print("=" * 60)
    print("Điều khiển:")
    print("  - Tay trái: Xòe bàn tay, nghiêng trái/phải để di chuyển")
    print("  - Tay trái: Nắm đấm để nhảy")
    print("  - Tay phải: Nắm đấm để bắn (nghiêng để bắn chéo)")
    print("  - Tay phải: 1 ngón để đổi súng 1")
    print("  - Tay phải: 2 ngón để đổi súng 2")
    print("-" * 60)
    print("Nhấn 'q' để thoát")
    print("Nhấn 'c' để calibrate tay trái (đặt vị trí cân bằng)")
    print("Nhấn 'r' để reset calibration")
    print("=" * 60)
    
    # Initialize recognizer
    recognizer = get_recognizer()
    
    # Start webcam
    success, message = recognizer.start_webcam(0)
    if not success:
        print(f"Error: {message}")
        return
    
    print(f"✓ {message}")
    print("Đang khởi tạo camera...")
    time.sleep(1)
    
    # Variables for display
    fps_display = 0
    fps_counter = 0
    fps_time = time.time()
    
    # Calibration flag
    calibrating = False
    calibration_hand_x = 0.5
    
    try:
        while True:
            # Get current frame
            frame = recognizer.current_frame
            if frame is None:
                time.sleep(0.01)
                continue
            
            # Make a copy for display
            display_frame = frame.copy()
            
            # Get latest gesture result
            result = recognizer.get_latest_result()
            
            # Calculate FPS for display
            fps_counter += 1
            current_time = time.time()
            if current_time - fps_time >= 1.0:
                fps_display = fps_counter
                fps_counter = 0
                fps_time = current_time
            
            # Draw FPS
            cv2.putText(display_frame, f"FPS: {fps_display}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Draw calibration status
            if recognizer.calibration_offset != 0:
                cv2.putText(display_frame, f"Calibration: {recognizer.calibration_offset:.2f}", (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            
            if calibrating:
                cv2.putText(display_frame, "CALIBRATING - Keep left hand steady!", (10, 90),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            
            # Draw hand information
            y_offset = 120
            
            if result and result.get('success'):
                # Left hand info
                left_hand = result.get('left_hand')
                if left_hand:
                    color = (0, 255, 0)  # Green
                    cv2.putText(display_frame, "=== LEFT HAND ===", (10, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                    y_offset += 25
                    
                    gesture = left_hand.get('gesture', 'UNKNOWN')
                    action = left_hand.get('action', 'IDLE')
                    tilt = left_hand.get('tilt_angle', 0)
                    action_detail = left_hand.get('action_detail', '')
                    
                    cv2.putText(display_frame, f"Gesture: {gesture}", (10, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                    y_offset += 20
                    cv2.putText(display_frame, f"Action: {action}", (10, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                    y_offset += 20
                    cv2.putText(display_frame, f"Tilt: {tilt}°", (10, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                    y_offset += 20
                    if action_detail:
                        cv2.putText(display_frame, f"Detail: {action_detail}", (10, y_offset),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                    y_offset += 30
                else:
                    cv2.putText(display_frame, "Left hand: NOT DETECTED", (10, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 100), 1)
                    y_offset += 30
                
                # Right hand info
                right_hand = result.get('right_hand')
                if right_hand:
                    color = (255, 165, 0)  # Orange
                    cv2.putText(display_frame, "=== RIGHT HAND ===", (10, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                    y_offset += 25
                    
                    gesture = right_hand.get('gesture', 'UNKNOWN')
                    action = right_hand.get('action', 'IDLE')
                    tilt = right_hand.get('tilt_angle', 0)
                    action_detail = right_hand.get('action_detail', '')
                    
                    cv2.putText(display_frame, f"Gesture: {gesture}", (10, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                    y_offset += 20
                    cv2.putText(display_frame, f"Action: {action}", (10, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                    y_offset += 20
                    cv2.putText(display_frame, f"Tilt: {tilt}°", (10, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                    y_offset += 20
                    if action_detail:
                        cv2.putText(display_frame, f"Detail: {action_detail}", (10, y_offset),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                    y_offset += 30
                else:
                    cv2.putText(display_frame, "Right hand: NOT DETECTED", (10, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 100), 1)
                    y_offset += 30
            else:
                cv2.putText(display_frame, "Waiting for gesture detection...", (10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (100, 100, 100), 1)
            
            # Draw guide on the right side
            guide_x = display_frame.shape[1] - 250
            guide_y = 30
            cv2.putText(display_frame, "CONTROLS GUIDE", (guide_x, guide_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            controls = [
                ("LEFT HAND:", ""),
                ("  Open + Tilt", "Move L/R"),
                ("  Fist", "Jump"),
                ("", ""),
                ("RIGHT HAND:", ""),
                ("  Fist", "Shoot"),
                ("  Fist + Tilt", "Shoot Diagonal"),
                ("  1 Finger", "Weapon 1"),
                ("  2 Fingers", "Weapon 2"),
            ]
            
            y = guide_y + 30
            for text1, text2 in controls:
                if text1 == "LEFT HAND:":
                    color = (0, 255, 0)
                elif text1 == "RIGHT HAND:":
                    color = (255, 165, 0)
                else:
                    color = (200, 200, 200)
                
                cv2.putText(display_frame, text1, (guide_x, y),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 1)
                if text2:
                    cv2.putText(display_frame, text2, (guide_x + 120, y),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)
                y += 20
            
            # Show the frame
            cv2.imshow("Gesture Recognition Test - CONTRA Game", display_frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                print("\nThoát chương trình...")
                break
            elif key == ord('c'):
                # Calibrate - get current left hand x position
                if result and result.get('left_hand'):
                    # Get left hand x position from frame (need to get from landmarks)
                    print("Calibrating... Vui lòng giữ tay trái ở vị trí cân bằng")
                    calibrating = True
                    calibrating_start = time.time()
                    
                    # Get x position from latest detection
                    # For now, use tilt angle to estimate
                    tilt = result.get('left_hand', {}).get('tilt_angle', 0)
                    # Set calibration offset based on current tilt
                    recognizer.calibration_offset = -tilt / 90.0
                    print(f"✓ Calibrated! Offset: {recognizer.calibration_offset:.3f}")
                    calibrating = False
                else:
                    print("✗ Không phát hiện tay trái để calibrate!")
            elif key == ord('r'):
                recognizer.calibration_offset = 0.0
                print("✓ Reset calibration!")
            
    except KeyboardInterrupt:
        print("\nNhận tín hiệu dừng...")
    except Exception as e:
        print(f"\nLỗi: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup
        print("Đang dừng webcam...")
        recognizer.stop_webcam()
        cv2.destroyAllWindows()
        release_recognizer()
        print("✓ Kết thúc test!")


if __name__ == "__main__":
    main()