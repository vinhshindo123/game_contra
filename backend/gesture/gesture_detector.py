"""
Abstract Base Class for Gesture Detection in CONTRA: HỒNG THỦY KÝ SINH.
Updated for dual-hand support with separate left/right hand processing.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import List, Optional, Tuple
import logging
import math

logger = logging.getLogger(__name__)


class GestureType(Enum):
    """Recognized hand gestures."""
    OPEN_HAND = auto()       # Xòe bàn tay → Movement (với độ nghiêng)
    FIST_UP = auto()         # Nắm đấm → Jump (tay trái)
    TRIGGER_PULL = auto()    # Nắm đấm tay phải → Bắn
    ONE_FINGER = auto()      # Số 1 (ngón trỏ) → Đổi súng 1
    TWO_FINGERS = auto()     # Số 2 (ngón trỏ+giữa) → Đổi súng 2
    UNKNOWN = auto()


class HandSide(Enum):
    """Which hand is being tracked."""
    LEFT = "left"
    RIGHT = "right"
    UNKNOWN = "unknown"


@dataclass
class HandLandmark:
    """Single hand landmark point."""
    x: float
    y: float
    z: float
    
    @classmethod
    def from_mediapipe(cls, landmark) -> "HandLandmark":
        return cls(x=landmark.x, y=landmark.y, z=landmark.z)
    
    def to_tuple(self) -> Tuple[float, float, float]:
        return (self.x, self.y, self.z)


@dataclass
class GestureResult:
    """Result of gesture detection for a single hand."""
    gesture: GestureType = GestureType.UNKNOWN
    confidence: float = 0.0
    hand_position: Tuple[float, float] = (0.5, 0.5)
    hand_offset_x: float = 0.0
    tilt_angle: float = 0.0           # Góc nghiêng cổ tay (-90 to 90)
    shoot_angle: float = 0.0          # Góc bắn (-90 to 90)
    gun_angle: float = 0.0
    hand_side: HandSide = HandSide.UNKNOWN
    raw_landmarks: List[HandLandmark] = field(default_factory=list)
    is_present: bool = False
    velocity: float = 0.0
    acceleration: float = 0.0
    previous_position: Tuple[float, float] = (0.5, 0.5)
    stationary_time: float = 0.0
    position_history: List[Tuple[float, float]] = field(default_factory=list)
    
    def get_move_direction(self) -> float:
        """Get movement direction from tilt angle (left hand)."""
        tilt = self.tilt_angle
        
        # Deadzone 20 độ
        if abs(tilt) < 20:
            return 0.0
        
        # Map tilt to speed
        speed = min(1.0, (abs(tilt) - 20) / 70)
        return -speed if tilt < 0 else speed
    
    def get_aim_direction(self) -> Tuple[float, float]:
        """Get aim direction from shoot angle."""
        angle_rad = math.radians(self.shoot_angle)
        return (math.cos(angle_rad), -math.sin(angle_rad))
    
    def to_dict(self) -> dict:
        return {
            "gesture": self.gesture.name,
            "confidence": round(self.confidence, 2),
            "hand_position": (round(self.hand_position[0], 3), round(self.hand_position[1], 3)),
            "tilt_angle": round(self.tilt_angle, 1),
            "shoot_angle": round(self.shoot_angle, 1),
            "hand_side": self.hand_side.value,
            "is_present": self.is_present,
        }


@dataclass
class DualHandResult:
    """Combined result for both hands."""
    left_hand: Optional[GestureResult] = None
    right_hand: Optional[GestureResult] = None
    timestamp: float = 0.0
    is_jump_pose: bool = False
    
    def is_any_hand_present(self) -> bool:
        return (self.left_hand and self.left_hand.is_present) or \
               (self.right_hand and self.right_hand.is_present)
    
    def is_both_hands_present(self) -> bool:
        return (self.left_hand and self.left_hand.is_present) and \
               (self.right_hand and self.right_hand.is_present)
    
    def get_primary_hand(self) -> Optional[GestureResult]:
        if self.right_hand and self.right_hand.is_present:
            return self.right_hand
        if self.left_hand and self.left_hand.is_present:
            return self.left_hand
        return None
    
    def to_dict(self) -> dict:
        return {
            "left_hand": self.left_hand.to_dict() if self.left_hand else None,
            "right_hand": self.right_hand.to_dict() if self.right_hand else None,
            "is_jump_pose": self.is_jump_pose,
            "any_hand": self.is_any_hand_present(),
            "both_hands": self.is_both_hands_present(),
        }


class GestureDetector(ABC):
    """Abstract base class for gesture detection systems."""
    
    def __init__(self, smoothing_factor: float = 0.7) -> None:
        self.smoothing_factor = smoothing_factor
        self._previous_left: Optional[GestureResult] = None
        self._previous_right: Optional[GestureResult] = None
        self._is_running: bool = False
        self._frame_count: int = 0
        logger.info(f"GestureDetector initialized with smoothing={smoothing_factor}")
    
    @abstractmethod
    def start(self) -> bool:
        pass
    
    @abstractmethod
    def stop(self) -> None:
        pass
    
    @abstractmethod
    def process_frame(self) -> DualHandResult:
        pass
    
    @abstractmethod
    def is_hand_present(self) -> bool:
        pass
    
    @abstractmethod
    def get_calibration_data(self) -> dict:
        pass
    
    def smooth_result(self, current: GestureResult, previous: Optional[GestureResult]) -> GestureResult:
        if previous is None or not previous.is_present:
            return current
        
        # Smooth tilt angle
        current.tilt_angle = previous.tilt_angle * self.smoothing_factor + \
                            current.tilt_angle * (1 - self.smoothing_factor)
        
        # Smooth shoot angle
        current.shoot_angle = previous.shoot_angle * self.smoothing_factor + \
                             current.shoot_angle * (1 - self.smoothing_factor)
        
        return current
    
    def get_frame_count(self) -> int:
        return self._frame_count
    
    def is_running(self) -> bool:
        return self._is_running