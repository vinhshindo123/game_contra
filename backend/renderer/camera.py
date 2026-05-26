"""
Camera System for CONTRA: HỒNG THỦY KÝ SINH.
Handles camera following, screen shake, zoom, and bounds.
"""

import logging
import random
import math
from typing import Optional, Tuple

from backend.config import (
    VIRTUAL_WIDTH,
    VIRTUAL_HEIGHT,
)

logger = logging.getLogger(__name__)


class Camera:
    """
    Camera that follows the player with smoothing and effects.
    
    Features:
    - Follow player with smoothing (lerp)
    - Screen shake (trauma-based decay)
    - Look-ahead (camera looks ahead in movement direction)
    - Bounds clamping (stays within stage limits)
    - Zoom effects (boss intros, cutscenes)
    """
    
    def __init__(self) -> None:
        # Position (top-left of camera view in world coordinates)
        self.x: float = 0.0
        self.y: float = 0.0
        
        # Target position (where camera wants to be)
        self._target_x: float = 0.0
        self._target_y: float = 0.0
        
        # Smoothing (0 = instant, 1 = no movement)
        self._smoothing: float = 0.08
        self._look_ahead_amount: float = 80.0  # Pixels ahead of player
        
        # Screen shake (trauma-based)
        self._trauma: float = 0.0  # 0-1
        self._trauma_decay: float = 0.8  # Per second
        self._max_shake: float = 15.0  # Max pixels to shake
        
        # Zoom
        self._zoom: float = 1.0
        self._zoom_target: float = 1.0
        self._zoom_speed: float = 3.0
        
        # Bounds
        self._min_x: float = 0.0
        self._max_x: float = 5000.0  # Stage length
        self._min_y: float = 0.0
        self._max_y: float = 0.0  # 0 = no vertical scrolling
        
        # Shake offsets
        self._shake_x: float = 0.0
        self._shake_y: float = 0.0
        
        logger.info("Camera initialized")
    
    def follow(
        self,
        target_x: float,
        target_y: float,
        delta_time: float,
        facing_right: bool = True,
        look_ahead: bool = True,
    ) -> None:
        """
        Follow a target (player) with smoothing.
        
        Args:
            target_x, target_y: Target position (player center)
            delta_time: Time since last frame
            facing_right: Player facing direction (for look-ahead)
            look_ahead: Whether to use look-ahead
        """
        # Calculate desired position (center player on screen)
        look_offset = 0
        if look_ahead:
            look_offset = self._look_ahead_amount if facing_right else -self._look_ahead_amount
        
        self._target_x = target_x - VIRTUAL_WIDTH / 2 + look_offset
        self._target_y = target_y - VIRTUAL_HEIGHT / 2
        
        # Smooth movement (lerp)
        self.x += (self._target_x - self.x) * self._smoothing * 60 * delta_time
        self.y += (self._target_y - self.y) * self._smoothing * 60 * delta_time
        
        # Clamp to bounds
        self._clamp_to_bounds()
        
        # Update trauma/shake
        self._update_shake(delta_time)
        
        # Update zoom
        self._update_zoom(delta_time)
    
    def move_to(
        self,
        x: float,
        y: float,
        instantly: bool = False,
    ) -> None:
        """
        Move camera to a specific position.
        
        Args:
            x, y: Target position
            instantly: If True, teleport camera
        """
        if instantly:
            self.x = x
            self.y = y
            self._target_x = x
            self._target_y = y
        else:
            self._target_x = x
            self._target_y = y
    
    def add_trauma(self, amount: float) -> None:
        """
        Add screen shake trauma.
        
        Args:
            amount: Trauma to add (0-1). Higher = more intense shake.
                   0.1 = light shake, 0.5 = moderate, 1.0 = extreme
        """
        self._trauma = min(1.0, self._trauma + amount)
        logger.debug(f"Camera trauma: +{amount:.2f} → {self._trauma:.2f}")
    
    def set_zoom(self, zoom: float, instantly: bool = False) -> None:
        """
        Set camera zoom level.
        
        Args:
            zoom: Zoom multiplier (1.0 = normal, 2.0 = 2x zoom)
            instantly: If True, set immediately
        """
        self._zoom_target = zoom
        if instantly:
            self._zoom = zoom
    
    def set_bounds(
        self,
        min_x: float = 0,
        max_x: float = 5000,
        min_y: float = 0,
        max_y: float = 0,
    ) -> None:
        """
        Set camera bounds.
        
        Args:
            min_x, max_x: Horizontal bounds (world coordinates)
            min_y, max_y: Vertical bounds (0 = no vertical scrolling)
        """
        self._min_x = min_x
        self._max_x = max_x
        self._min_y = min_y
        self._max_y = max_y
    
    def get_shake_offset(self) -> Tuple[float, float]:
        """Get current screen shake offset."""
        return (self._shake_x, self._shake_y)
    
    def get_zoom(self) -> float:
        """Get current zoom level."""
        return self._zoom
    
    def get_position(self) -> Tuple[float, float]:
        """Get current camera position."""
        return (self.x, self.y)
    
    def get_visible_bounds(self) -> Tuple[float, float, float, float]:
        """
        Get visible area in world coordinates.
        
        Returns:
            (left, top, right, bottom)
        """
        return (
            self.x,
            self.y,
            self.x + VIRTUAL_WIDTH / self._zoom,
            self.y + VIRTUAL_HEIGHT / self._zoom,
        )
    
    def is_visible(
        self,
        x: float,
        y: float,
        width: float = 32,
        height: float = 32,
        margin: float = 50,
    ) -> bool:
        """
        Check if an object is visible on camera.
        
        Args:
            x, y: Object position
            width, height: Object size
            margin: Extra margin around screen
            
        Returns:
            True if visible
        """
        left, top, right, bottom = self.get_visible_bounds()
        return (
            x + width > left - margin
            and x < right + margin
            and y + height > top - margin
            and y < bottom + margin
        )
    
    def _update_shake(self, delta_time: float) -> None:
        """Update screen shake based on trauma."""
        if self._trauma > 0.001:
            # Decay trauma
            self._trauma = max(0, self._trauma - self._trauma_decay * delta_time)
            
            # Calculate shake
            shake = self._trauma * self._trauma  # Quadratic for smoother feel
            self._shake_x = random.uniform(-1, 1) * shake * self._max_shake
            self._shake_y = random.uniform(-1, 1) * shake * self._max_shake * 0.7
        else:
            self._trauma = 0.0
            self._shake_x = 0.0
            self._shake_y = 0.0
    
    def _update_zoom(self, delta_time: float) -> None:
        """Smooth zoom transition."""
        if abs(self._zoom - self._zoom_target) > 0.001:
            self._zoom += (self._zoom_target - self._zoom) * self._zoom_speed * delta_time
    
    def _clamp_to_bounds(self) -> None:
        """Clamp camera position to bounds."""
        self.x = max(self._min_x, min(self._max_x - VIRTUAL_WIDTH / self._zoom, self.x))
        
        if self._max_y > 0:
            self.y = max(self._min_y, min(self._max_y - VIRTUAL_HEIGHT / self._zoom, self.y))
    
    def reset(self) -> None:
        """Reset camera to defaults."""
        self.x = 0.0
        self.y = 0.0
        self._target_x = 0.0
        self._target_y = 0.0
        self._trauma = 0.0
        self._shake_x = 0.0
        self._shake_y = 0.0
        self._zoom = 1.0
        self._zoom_target = 1.0
        logger.debug("Camera reset")
    
    def get_state(self) -> dict:
        """Get camera state."""
        return {
            "x": round(self.x, 1),
            "y": round(self.y, 1),
            "zoom": round(self._zoom, 2),
            "shake_x": round(self._shake_x, 1),
            "shake_y": round(self._shake_y, 1),
            "trauma": round(self._trauma, 3),
            "bounds": {
                "min_x": self._min_x,
                "max_x": self._max_x,
            },
        }