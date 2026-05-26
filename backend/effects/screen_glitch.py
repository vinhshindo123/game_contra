"""
Screen Glitch Effect for CONTRA: HỒNG THỦY KÝ SINH.
Creates analog glitch/distortion effects based on infection level.
"""

import logging
import random
from typing import Optional, Tuple

from backend.config import (
    InfectionStage,
    GLITCH_INTERVAL_MIN,
    GLITCH_INTERVAL_MAX,
    GLITCH_DURATION,
)
from backend.core.event_system import EventSystem, GameEvent

logger = logging.getLogger(__name__)


class ScreenGlitch:
    """
    Screen glitch and distortion effects.
    
    Triggers:
    - Random intervals when infection stage ≥ 1
    - On infection stage changes
    - During boss attacks
    - During jump-scares
    
    Effect types:
    - Chromatic aberration (color channel shift)
    - Scan lines (horizontal line artifacts)
    - Screen shake
    - Color inversion flash
    - Static noise
    - Image tearing
    """
    
    def __init__(self) -> None:
        self._events = EventSystem()
        
        # Glitch state
        self._is_active: bool = False
        self._timer: float = 0.0
        self._duration: float = 0.5
        self._intensity: float = 0.0  # 0-1
        
        # Random trigger
        self._random_timer: float = 5.0
        
        # Current effect parameters (sent to frontend)
        self._chromatic_offset: float = 0.0
        self._scanline_intensity: float = 0.0
        self._noise_amount: float = 0.0
        self._shake_x: float = 0.0
        self._shake_y: float = 0.0
        self._color_invert: bool = False
        
        # Infection-driven glitch frequency
        self._infection_stage: InfectionStage = InfectionStage.CLEAN
        
        # Subscribe to events
        self._events.subscribe(GameEvent.INFECTION_STAGE_CHANGED, self._on_infection_changed)
        self._events.subscribe("REQUEST_SCREEN_GLITCH", self._on_glitch_requested)
        self._events.subscribe(GameEvent.SCREEN_SHAKE, self._on_screen_shake)
        
        logger.info("ScreenGlitch initialized")
    
    def update(self, delta_time: float, infection_stage: InfectionStage) -> dict:
        """
        Update glitch effects and return current parameters.
        
        Args:
            delta_time: Time since last frame
            infection_stage: Current player infection stage
            
        Returns:
            Dict of current effect parameters for frontend
        """
        self._infection_stage = infection_stage
        
        # Update timers
        if self._is_active:
            self._timer -= delta_time
            if self._timer <= 0:
                self._end_glitch()
            else:
                self._update_glitch_params()
        
        # Random trigger for ambient glitches
        if infection_stage != InfectionStage.CLEAN and not self._is_active:
            self._random_timer -= delta_time
            if self._random_timer <= 0:
                self._trigger_random_glitch()
        
        # Decay shake
        if self._shake_x != 0 or self._shake_y != 0:
            self._shake_x *= 0.85
            self._shake_y *= 0.85
            if abs(self._shake_x) < 0.1:
                self._shake_x = 0.0
            if abs(self._shake_y) < 0.1:
                self._shake_y = 0.0
        
        return self._get_effect_params()
    
    def _trigger_random_glitch(self) -> None:
        """Trigger a random ambient glitch based on infection stage."""
        self._is_active = True
        
        # Intensity based on infection
        if self._infection_stage == InfectionStage.STAGE_1:
            self._intensity = random.uniform(0.1, 0.3)
            self._duration = random.uniform(0.2, 0.5)
        elif self._infection_stage == InfectionStage.STAGE_2:
            self._intensity = random.uniform(0.3, 0.6)
            self._duration = random.uniform(0.3, 0.7)
        elif self._infection_stage == InfectionStage.STAGE_3:
            self._intensity = random.uniform(0.5, 0.9)
            self._duration = random.uniform(0.4, 1.0)
        else:
            self._intensity = 0.1
            self._duration = 0.3
        
        self._timer = self._duration
        
        # Reset random timer
        self._random_timer = random.uniform(GLITCH_INTERVAL_MIN, GLITCH_INTERVAL_MAX)
        
        logger.debug(
            f"Random glitch triggered: intensity={self._intensity:.1f}, "
            f"duration={self._duration:.2f}s"
        )
        
        self._events.emit(GameEvent.GLITCH_TRIGGERED, intensity=self._intensity)
    
    def _update_glitch_params(self) -> None:
        """Update glitch parameters while active."""
        progress = 1.0 - (self._timer / self._duration)
        
        # Chromatic aberration: peak in middle, fade at edges
        self._chromatic_offset = self._intensity * 8.0 * (
            1.0 - abs(progress - 0.5) * 2.0
        )
        
        # Scan lines
        self._scanline_intensity = self._intensity * 0.5 * random.random()
        
        # Noise
        self._noise_amount = self._intensity * 0.3 * random.random()
        
        # Screen shake
        self._shake_x = self._intensity * random.uniform(-3, 3)
        self._shake_y = self._intensity * random.uniform(-2, 2)
        
        # Color inversion flash (rare)
        self._color_invert = random.random() < (self._intensity * 0.1)
    
    def _end_glitch(self) -> None:
        """End the glitch effect."""
        self._is_active = False
        self._intensity = 0.0
        self._chromatic_offset = 0.0
        self._scanline_intensity = 0.0
        self._noise_amount = 0.0
        self._color_invert = False
        
        logger.debug("Glitch ended")
        self._events.emit(GameEvent.GLITCH_ENDED)
    
    def _get_effect_params(self) -> dict:
        """Get current effect parameters for frontend rendering."""
        return {
            "is_active": self._is_active,
            "intensity": round(self._intensity, 2),
            "chromatic_offset": round(self._chromatic_offset, 2),
            "scanline_intensity": round(self._scanline_intensity, 2),
            "noise_amount": round(self._noise_amount, 2),
            "shake_x": round(self._shake_x, 2),
            "shake_y": round(self._shake_y, 2),
            "color_invert": self._color_invert,
            "infection_stage": self._infection_stage.value,
        }
    
    # ==================== EVENT HANDLERS ====================
    
    def _on_infection_changed(self, **kwargs) -> None:
        """Handle infection stage change."""
        new_stage = kwargs.get("new_stage")
        if new_stage and new_stage != InfectionStage.CLEAN:
            self._is_active = True
            self._intensity = new_stage.value * 0.3
            self._duration = GLITCH_DURATION * new_stage.value
            self._timer = self._duration
            self._random_timer = random.uniform(GLITCH_INTERVAL_MIN, GLITCH_INTERVAL_MAX)
            logger.debug(f"Glitch from infection change to stage {new_stage.value}")
    
    def _on_glitch_requested(self, **kwargs) -> None:
        """Handle external glitch request (from boss, jump-scare, etc.)."""
        self._is_active = True
        self._intensity = kwargs.get("intensity", 0.5)
        self._duration = kwargs.get("duration", 0.5)
        self._timer = self._duration
        
        logger.debug(f"External glitch: intensity={self._intensity}, duration={self._duration}")
    
    def _on_screen_shake(self, **kwargs) -> None:
        """Handle screen shake event."""
        intensity = kwargs.get("intensity", 5.0)
        self._shake_x = random.uniform(-intensity, intensity)
        self._shake_y = random.uniform(-intensity * 0.7, intensity * 0.7)
    
    def reset(self) -> None:
        """Reset glitch state."""
        self._is_active = False
        self._timer = 0.0
        self._intensity = 0.0
        self._chromatic_offset = 0.0
        self._scanline_intensity = 0.0
        self._noise_amount = 0.0
        self._shake_x = 0.0
        self._shake_y = 0.0
        self._color_invert = False
        self._random_timer = 5.0
        logger.debug("ScreenGlitch reset")