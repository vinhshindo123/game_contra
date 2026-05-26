"""
MediaPipe Hands Detector for CONTRA: HỒNG THỦY KÝ SINH.
Integrates Google MediaPipe for real-time dual-hand gesture detection.
"""

import logging
import time
from typing import List, Optional, Tuple

import numpy as np

from backend.config import (
    MEDIAPIPE_MAX_HANDS,
    MEDIAPIPE_DETECTION_CONFIDENCE,
    MEDIAPIPE_TRACKING_CONFIDENCE,
    MEDIAPIPE_MODEL_COMPLEXITY,
    GESTURE_SMOOTHING_FACTOR,
)
from backend.gesture.gesture_detector import (
    GestureDetector,
    GestureResult,
    DualHandResult,
    HandLandmark,
    HandSide,
    GestureType,
)
from backend.gesture.gesture_classifier import GestureClassifier

logger = logging.getLogger(__name__)


class MediaPipeDetector(GestureDetector):
    """
    Gesture detector using Google MediaPipe Hands.
    
    Features:
    - Detects up to 2 hands simultaneously
    - 21 landmarks per hand
    - Real-time processing (30fps target)
    - Smoothing to reduce jitter
    - Left/right hand identification
    
    Setup:
    1. Install mediapipe: pip install mediapipe
    2. Ensure webcam is accessible
    3. Create detector and call start()
    4. Call process_frame() each frame
    """
    
    def __init__(self, smoothing_factor: float = GESTURE_SMOOTHING_FACTOR) -> None:
        """
        Initialize MediaPipe detector.
        
        Args:
            smoothing_factor: Hand position smoothing (0-1)
        """
        super().__init__(smoothing_factor)
        
        self._mp_hands = None
        self._hands = None
        self._mp_drawing = None
        
        self._cap = None  # OpenCV VideoCapture
        self._classifier = GestureClassifier()
        
        # Performance tracking
        self._last_process_time: float = 0.0
        self._fps: float = 0.0
        self._fps_update_timer: float = 0.0
        
        logger.info("MediaPipeDetector created")
    
    def start(self, camera_id: int = 0) -> bool:
        """
        Start webcam capture and MediaPipe.
        
        Args:
            camera_id: Camera device ID (0 = default webcam)
            
        Returns:
            True if started successfully
        """
        try:
            import mediapipe as mp
            
            # SỬA: Dùng mp.solutions trực tiếp (không qua attribute)
            self._mp_hands = mp.solutions.hands
            self._mp_drawing = mp.solutions.drawing_utils
            
            # Initialize MediaPipe Hands
            self._hands = self._mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=MEDIAPIPE_MAX_HANDS,
                min_detection_confidence=MEDIAPIPE_DETECTION_CONFIDENCE,
                min_tracking_confidence=MEDIAPIPE_TRACKING_CONFIDENCE,
                model_complexity=MEDIAPIPE_MODEL_COMPLEXITY,
            )
            
            # Open webcam
            import cv2
            self._cap = cv2.VideoCapture(camera_id)
            
            if not self._cap.isOpened():
                logger.error(f"Cannot open camera {camera_id}")
                return False
            
            # Set webcam properties for performance
            self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self._cap.set(cv2.CAP_PROP_FPS, 30)
            
            self._is_running = True
            logger.info(
                f"MediaPipe detector started (camera={camera_id}, "
                f"max_hands={MEDIAPIPE_MAX_HANDS})"
            )
            return True
            
        except ImportError:
            logger.error(
                "MediaPipe not installed. Run: pip install mediapipe opencv-python"
            )
            return False
        except AttributeError as e:
            logger.error(f"MediaPipe attribute error: {e}. Try upgrading mediapipe: pip install --upgrade mediapipe")
            return False
        except Exception as e:
            logger.error(f"Failed to start MediaPipe detector: {e}")
            return False
    
    def stop(self) -> None:
        """Stop webcam and release resources."""
        self._is_running = False
        
        if self._cap:
            self._cap.release()
            self._cap = None
        
        if self._hands:
            self._hands.close()
            self._hands = None
        
        logger.info("MediaPipe detector stopped")
    
    def process_frame(self) -> DualHandResult:
        """
        Process one frame from the webcam.
        
        Returns:
            DualHandResult with both hands analyzed
        """
        if not self._is_running or not self._cap:
            return DualHandResult(timestamp=time.time())
        
        start_time = time.time()
        self._frame_count += 1
        
        try:
            # Read frame
            ret, frame = self._cap.read()
            if not ret:
                logger.warning("Failed to read frame from webcam")
                return DualHandResult(timestamp=time.time())
            
            # Flip horizontally for mirror effect
            frame = np.fliplr(frame)
            
            # Convert to RGB
            import cv2
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Process with MediaPipe
            results = self._hands.process(frame_rgb)
            
            # Parse results
            dual_result = self._parse_results(results)
            
            # Update FPS
            self._last_process_time = time.time() - start_time
            self._update_fps()
            
            return dual_result
            
        except Exception as e:
            logger.error(f"Error processing frame: {e}", exc_info=True)
            return DualHandResult(timestamp=time.time())
    
    def _parse_results(self, results) -> DualHandResult:
        """Parse MediaPipe results into DualHandResult."""
        dual = DualHandResult(timestamp=time.time())
        
        if not results.multi_hand_landmarks:
            return dual
        
        for hand_idx, hand_landmarks in enumerate(results.multi_hand_landmarks):
            # Determine hand side
            hand_side = HandSide.UNKNOWN
            if results.multi_handedness:
                handedness = results.multi_handedness[hand_idx]
                label = handedness.classification[0].label.lower()
                hand_side = HandSide.LEFT if label == "left" else HandSide.RIGHT
            
            # Convert landmarks
            landmarks = [HandLandmark.from_mediapipe(lm) for lm in hand_landmarks.landmark]
            
            # Classify gesture (returns gesture, confidence, tilt_angle, shoot_angle)
            gesture, confidence, tilt_angle, shoot_angle = self._classifier.classify(landmarks, hand_side)
            
            # Get hand position
            hand_pos = (landmarks[0].x, landmarks[0].y)
            
            # Create result
            result = GestureResult(
                gesture=gesture,
                confidence=confidence,
                hand_position=hand_pos,
                tilt_angle=tilt_angle,
                shoot_angle=shoot_angle,
                hand_side=hand_side,
                raw_landmarks=landmarks,
                is_present=True,
            )
            
            # Apply smoothing
            if hand_side == HandSide.LEFT:
                result = self.smooth_result(result, self._previous_left)
                self._previous_left = result
                dual.left_hand = result
            else:
                result = self.smooth_result(result, self._previous_right)
                self._previous_right = result
                dual.right_hand = result
        
        return dual
    
    def _update_fps(self) -> None:
        """Update FPS counter."""
        if self._last_process_time > 0:
            current_fps = 1.0 / self._last_process_time
            self._fps = self._fps * 0.9 + current_fps * 0.1  # EMA
    
    def is_hand_present(self) -> bool:
        """Check if any hand is detected."""
        return (
            (self._previous_left and self._previous_left.is_present) or
            (self._previous_right and self._previous_right.is_present)
        )
    
    def get_calibration_data(self) -> dict:
        """Get calibration info."""
        return {
            "fps": round(self._fps, 1),
            "smoothing_factor": self.smoothing_factor,
            "max_hands": MEDIAPIPE_MAX_HANDS,
            "detection_confidence": MEDIAPIPE_DETECTION_CONFIDENCE,
            "is_running": self._is_running,
            "hands_detected": self.is_hand_present(),
            "frame_count": self._frame_count,
        }
    
    def get_fps(self) -> float:
        """Get current detection FPS."""
        return self._fps
    
    def process_frame_bytes(self, frame) -> Optional[DualHandResult]:
        """
        Process a frame from bytes or numpy array and return gesture result.
        
        Args:
            frame: Can be either:
                - numpy array (from OpenCV imdecode)
                - bytes (raw image bytes)
                
        Returns:
            DualHandResult with detected gestures, or None if processing failed
        """
        if not self._is_running or not self._hands:
            logger.warning("MediaPipe detector not running")
            return None
        
        try:
            start_time = time.time()
            self._frame_count += 1
            
            import cv2
            import numpy as np  # ← DI CHUYỂN LÊN ĐẦU HÀM
            
            # Handle bytes input
            if isinstance(frame, bytes):
                nparr = np.frombuffer(frame, np.uint8)
                frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            # Check if frame is valid numpy array
            if frame is None or not hasattr(frame, 'shape'):
                logger.warning("Invalid frame format")
                return None
            
            # Flip horizontally for mirror effect (optional)
            frame = np.fliplr(frame)
            
            # Convert BGR to RGB (MediaPipe expects RGB)
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Process with MediaPipe
            results = self._hands.process(frame_rgb)
            
            # Parse results
            dual_result = self._parse_results(results)
            
            # Update FPS
            self._last_process_time = time.time() - start_time
            self._update_fps()
            
            return dual_result
            
        except Exception as e:
            logger.error(f"Error processing frame bytes: {e}", exc_info=True)
            return None
        
    def __del__(self) -> None:
        """Cleanup on destruction."""
        self.stop()