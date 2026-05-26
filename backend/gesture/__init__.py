"""
Gesture module for CONTRA: HỒNG THỦY KÝ SINH.
Simple dual-hand gesture control: left hand move, right hand shoot.
"""

from backend.gesture.gesture_detector import (
    GestureDetector,
    GestureType,
    HandSide,
    HandLandmark,
    GestureResult,
    DualHandResult,
)
from backend.gesture.mediapipe_detector import MediaPipeDetector
from backend.gesture.gesture_classifier import GestureClassifier
from backend.gesture.simple_controller import SimpleController

__all__ = [
    # Base
    "GestureDetector",
    "GestureType",
    "HandSide",
    "HandLandmark",
    "GestureResult",
    "DualHandResult",
    
    # Detector
    "MediaPipeDetector",
    
    # Classifier
    "GestureClassifier",
    
    # Controller
    "SimpleController",
]