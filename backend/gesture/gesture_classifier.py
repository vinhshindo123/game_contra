"""
Simple Gesture Classifier for CONTRA.
Based on tested logic from test_gesture.py
"""

import math
from typing import List, Tuple

from backend.gesture.gesture_detector import (
    GestureType,
    HandSide,
    HandLandmark,
    GestureResult,
    DualHandResult,
)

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


class GestureClassifier:
    """Gesture classifier based on finger states and wrist tilt."""
    
    FINGER_EXTENDED_THRESHOLD = 0.12
    TILT_THRESHOLD = 20
    
    def __init__(self):
        self.prev_tilt = {"left": 0.0, "right": 0.0}
        self.smoothing = 0.6
    
    def is_finger_extended(self, landmarks: List[HandLandmark], tip_idx: int, base_idx: int) -> bool:
        tip = landmarks[tip_idx]
        base = landmarks[base_idx]
        dist = math.sqrt((tip.x - base.x)**2 + (tip.y - base.y)**2)
        return dist > self.FINGER_EXTENDED_THRESHOLD
    
    def is_thumb_curled(self, landmarks: List[HandLandmark]) -> bool:
        thumb_tip = landmarks[THUMB_TIP]
        index_mcp = landmarks[INDEX_MCP]
        dist_to_palm = math.sqrt((thumb_tip.x - index_mcp.x)**2 + (thumb_tip.y - index_mcp.y)**2)
        return dist_to_palm < 0.1
    
    def get_extended_fingers(self, landmarks: List[HandLandmark]) -> List[str]:
        fingers = []
        
        # Thumb
        thumb_tip = landmarks[THUMB_TIP]
        thumb_mcp = landmarks[THUMB_MCP]
        index_mcp = landmarks[INDEX_MCP]
        thumb_dist = math.sqrt((thumb_tip.x - thumb_mcp.x)**2 + (thumb_tip.y - thumb_mcp.y)**2)
        if thumb_dist > self.FINGER_EXTENDED_THRESHOLD and thumb_tip.x > index_mcp.x:
            fingers.append("THUMB")
        
        # Index
        if self.is_finger_extended(landmarks, INDEX_TIP, INDEX_MCP):
            fingers.append("INDEX")
        
        # Middle
        if self.is_finger_extended(landmarks, MIDDLE_TIP, MIDDLE_MCP):
            fingers.append("MIDDLE")
        
        # Ring
        if self.is_finger_extended(landmarks, RING_TIP, RING_MCP):
            fingers.append("RING")
        
        # Pinky
        if self.is_finger_extended(landmarks, PINKY_TIP, PINKY_MCP):
            fingers.append("PINKY")
        
        return fingers
    
    def is_fist(self, landmarks: List[HandLandmark]) -> bool:
        """Check if hand is making a fist."""
        index_extended = self.is_finger_extended(landmarks, INDEX_TIP, INDEX_MCP)
        middle_extended = self.is_finger_extended(landmarks, MIDDLE_TIP, MIDDLE_MCP)
        ring_extended = self.is_finger_extended(landmarks, RING_TIP, RING_MCP)
        pinky_extended = self.is_finger_extended(landmarks, PINKY_TIP, PINKY_MCP)
        thumb_curled = self.is_thumb_curled(landmarks)
        
        return (not index_extended and not middle_extended and 
                not ring_extended and not pinky_extended and thumb_curled)
    
    def calculate_wrist_tilt(self, landmarks: List[HandLandmark]) -> float:
        """Calculate wrist tilt angle (-90 to 90)."""
        wrist = landmarks[WRIST]
        middle_mcp = landmarks[MIDDLE_MCP]
        
        dx = middle_mcp.x - wrist.x
        dy = middle_mcp.y - wrist.y
        
        angle_rad = math.atan2(dy, dx)
        angle_deg = math.degrees(angle_rad)
        
        tilt = angle_deg + 90
        return max(-90.0, min(90.0, tilt))
    
    def get_shoot_angle(self, tilt_angle: float) -> float:
        """Get shoot angle from wrist tilt (right hand)."""
        if abs(tilt_angle) < 15:
            return 0.0
        return tilt_angle
    
    def classify(self, landmarks: List[HandLandmark], hand_side: HandSide = HandSide.UNKNOWN) -> Tuple[GestureType, float, float, float]:
        """Returns: (GestureType, confidence, tilt_angle, shoot_angle)"""
        if not landmarks or len(landmarks) < 21:
            return GestureType.UNKNOWN, 0.0, 0.0, 0.0
        
        # Calculate wrist tilt
        raw_tilt = self.calculate_wrist_tilt(landmarks)
        side_key = "left" if hand_side == HandSide.LEFT else "right"
        smoothed_tilt = self.prev_tilt[side_key] * self.smoothing + raw_tilt * (1 - self.smoothing)
        self.prev_tilt[side_key] = smoothed_tilt
        
        # Check for FIST first
        if self.is_fist(landmarks):
            if hand_side == HandSide.LEFT:
                return GestureType.FIST_UP, 0.95, smoothed_tilt, 0.0
            else:
                shoot_angle = self.get_shoot_angle(smoothed_tilt)
                return GestureType.TRIGGER_PULL, 0.95, smoothed_tilt, shoot_angle
        
        # Get extended fingers
        extended = self.get_extended_fingers(landmarks)
        extended_count = len(extended)
        
        # ONE_FINGER
        if extended == ["INDEX"] or (len(extended) == 1 and "INDEX" in extended):
            return GestureType.ONE_FINGER, 0.9, smoothed_tilt, 0.0
        
        # TWO_FINGERS
        if set(extended) == {"INDEX", "MIDDLE"}:
            return GestureType.TWO_FINGERS, 0.9, smoothed_tilt, 0.0
        
        # OPEN_HAND
        if extended_count >= 3:
            return GestureType.OPEN_HAND, 0.85, smoothed_tilt, 0.0
        
        return GestureType.UNKNOWN, 0.3, smoothed_tilt, 0.0
    
    def classify_combined(self, dual: DualHandResult) -> DualHandResult:
        """Detect gestures that require both hands."""
        left = dual.left_hand
        right = dual.right_hand
        
        if left and right and left.is_present and right.is_present:
            if left.gesture == GestureType.FIST_UP and right.gesture == GestureType.TRIGGER_PULL:
                dual.is_jump_pose = True
        
        return dual