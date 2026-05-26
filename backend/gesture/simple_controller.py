"""
Simple Controller for CONTRA.
Left hand → move (tilt), Left hand fist → jump, Right hand fist → shoot with angle,
Right hand 1 finger → weapon 1, Right hand 2 fingers → weapon 2.
"""

import logging
import math
from typing import Optional

from backend.gesture.gesture_detector import DualHandResult, GestureResult, GestureType

logger = logging.getLogger(__name__)


class SimpleController:
    """Simple dual-hand controller with wrist tilt control."""
    
    def __init__(self) -> None:
        # Jump state
        self._jump_cooldown: float = 0.0
        self._jump_cooldown_time: float = 0.3
        self._was_jumping: bool = False
        
        # Weapon switching
        self._weapon_cooldown: float = 0.0
        self._weapon_cooldown_time: float = 0.3
        self._last_weapon_gesture: str = ""
        
        # Current action state
        self.move_direction: float = 0.0
        self.aim_x: float = 1.0
        self.aim_y: float = 0.0
        self.is_jumping: bool = False
        self.is_shooting: bool = False
        self.wants_switch_weapon: int = 0
        
        logger.info("SimpleController initialized")
    
    def process(self, dual_result: DualHandResult, delta_time: float) -> dict:
        """Process gesture results and update action states."""
        left = dual_result.left_hand
        right = dual_result.right_hand
        
        # 1. MOVEMENT (left hand open hand with tilt)
        self.move_direction = self._get_move_direction(left)
        
        # 2. JUMP (left hand fist)
        self._process_jump(left, delta_time)
        
        # 3. SHOOT with angle (right hand fist)
        self._process_shoot(right, delta_time)
        
        # 4. Update aim direction from right hand tilt
        self._update_aim_direction(right)
        
        # 5. WEAPON SWITCH (right hand 1 or 2 fingers)
        self._process_weapon_switch(right, delta_time)
        
        return self.get_action_state()
    
    def _get_move_direction(self, left: Optional[GestureResult]) -> float:
        """Get movement direction from left hand tilt."""
        if not left or not left.is_present:
            return 0.0
        
        if left.gesture != GestureType.OPEN_HAND:
            return 0.0
        
        tilt = left.tilt_angle
        
        if abs(tilt) < 20:
            return 0.0
        
        speed = min(1.0, (abs(tilt) - 20) / 70)
        return -speed if tilt < 0 else speed
    
    def _process_jump(self, left: Optional[GestureResult], delta_time: float) -> None:
        """Process jump gesture (left hand fist)."""
        self._jump_cooldown -= delta_time
        self.is_jumping = False
        
        if not left or not left.is_present:
            self._was_jumping = False
            return
        
        wants_jump = left.gesture == GestureType.FIST_UP
        
        if wants_jump and not self._was_jumping and self._jump_cooldown <= 0:
            self._jump_cooldown = self._jump_cooldown_time
            self.is_jumping = True
            logger.debug("JUMP triggered!")
        
        self._was_jumping = wants_jump
    
    def _process_shoot(self, right: Optional[GestureResult], delta_time: float) -> None:
        """Process shoot gesture (right hand fist)."""
        self.is_shooting = False
        
        if not right or not right.is_present:
            return
        
        if right.gesture == GestureType.TRIGGER_PULL:
            self.is_shooting = True
    
    def _update_aim_direction(self, right: Optional[GestureResult]) -> None:
        """Update aim direction from right hand tilt angle."""
        if not right or not right.is_present:
            return
        
        if right.gesture == GestureType.TRIGGER_PULL:
            shoot_angle = right.shoot_angle
            
            # Convert angle to direction vector
            angle_rad = math.radians(shoot_angle)
            self.aim_x = math.cos(angle_rad)
            self.aim_y = -math.sin(angle_rad)
            
            # Normalize
            mag = math.sqrt(self.aim_x**2 + self.aim_y**2)
            if mag > 0:
                self.aim_x /= mag
                self.aim_y /= mag
        else:
            # Default aim straight right
            self.aim_x = 1.0
            self.aim_y = 0.0
    
    def _process_weapon_switch(self, right: Optional[GestureResult], delta_time: float) -> None:
        """Process weapon switch (1 finger = weapon 1, 2 fingers = weapon 2)."""
        self._weapon_cooldown -= delta_time
        self.wants_switch_weapon = 0
        
        if not right or not right.is_present:
            self._last_weapon_gesture = ""
            return
        
        current_gesture = ""
        target_weapon = 0
        
        if right.gesture == GestureType.ONE_FINGER:
            current_gesture = "one_finger"
            target_weapon = 1
        elif right.gesture == GestureType.TWO_FINGERS:
            current_gesture = "two_fingers"
            target_weapon = 2
        
        if current_gesture and current_gesture != self._last_weapon_gesture:
            if self._weapon_cooldown <= 0:
                self.wants_switch_weapon = target_weapon
                self._weapon_cooldown = self._weapon_cooldown_time
                logger.debug(f"Switch to weapon {target_weapon} triggered!")
        
        self._last_weapon_gesture = current_gesture
    
    def get_action_state(self) -> dict:
        """Get all current action values."""
        return {
            "move_direction": round(self.move_direction, 2),
            "aim_x": round(self.aim_x, 2),
            "aim_y": round(self.aim_y, 2),
            "is_jumping": self.is_jumping,
            "is_shooting": self.is_shooting,
            "wants_switch_weapon": self.wants_switch_weapon,
        }
    
    def calibrate(self, left_x: float) -> None:
        """Calibrate movement center."""
        logger.info(f"Calibrated with hand_x={left_x}")
    
    def reset(self) -> None:
        """Reset all controllers."""
        self.move_direction = 0.0
        self.aim_x = 1.0
        self.aim_y = 0.0
        self.is_jumping = False
        self.is_shooting = False
        self.wants_switch_weapon = 0
        self._jump_cooldown = 0.0
        self._was_jumping = False
        self._weapon_cooldown = 0.0
        self._last_weapon_gesture = ""
        logger.debug("SimpleController reset")