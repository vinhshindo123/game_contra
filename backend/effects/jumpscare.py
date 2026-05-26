"""
Jump-scare Manager for CONTRA: HỒNG THỦY KÝ SINH.
Manages all jump-scare events across the 5 stages.
"""

import logging
import random
from typing import Dict, List, Optional

from backend.config import (
    JUMPSCARE_DURATION,
    JUMPSCARE_COOLDOWN,
)
from backend.core.event_system import EventSystem, GameEvent

logger = logging.getLogger(__name__)


class JumpScareManager:
    """
    Manages jump-scare events throughout the game.
    
    Each stage has at least one scripted jump-scare at a specific moment.
    Additional random jump-scares can occur at high infection levels.
    
    Jump-scare data:
    - Image type (what appears on screen)
    - Audio (scream, glass break, etc.)
    - Duration (how long it stays)
    - Cooldown (minimum time between scares)
    """
    
    def __init__(self) -> None:
        self._events = EventSystem()
        
        # Cooldown
        self._cooldown_timer: float = 0.0
        
        # Current jump-scare
        self._is_active: bool = False
        self._timer: float = 0.0
        self._current_scare: Optional[dict] = None
        
        # Jump-scare definitions for each stage
        self._stage_scares: Dict[int, dict] = {
            1: {
                "name": "Xác chết từ cống",
                "trigger": "boss_death",
                "image": "jumpscare_corpse_sewer",
                "audio": "jumpscare_scream",
                "duration": 0.5,
                "description": "A corpse lunges from a sewer drain during escape sequence"
            },
            2: {
                "name": "Gương mặt trắng",
                "trigger": "dark_corridor",
                "image": "jumpscare_white_face",
                "audio": "jumpscare_whisper",
                "duration": 0.5,
                "description": "White eyeless face appears on screen in dark corridor"
            },
            3: {
                "name": "Giọng nữ thì thầm",
                "trigger": "dense_fog",
                "image": "jumpscare_bone_trees",
                "audio": "jumpscare_female_whisper",
                "duration": 3.0,
                "description": "Screen goes black 3s, female voice whispers, trees become bones"
            },
            4: {
                "name": "Xác rơi + Máy ép",
                "trigger": "boss_room_entrance",
                "image": "jumpscare_falling_corpse",
                "audio": "jumpscare_crush",
                "duration": 1.0,
                "description": "Corpse falls from ceiling and gets crushed by machine"
            },
            5: {
                "name": "Khuôn mặt biến dạng",
                "trigger": "boss_phase3_10percent",
                "image": "jumpscare_player_face",
                "audio": "jumpscare_silent_scream",
                "duration": 0.3,
                "description": "Player's distorted face from webcam appears for 0.3s"
            },
        }
        
        # Subscribe to events
        self._events.subscribe(GameEvent.JUMPSCARE_TRIGGERED, self._on_jumpscare_triggered)
        self._events.subscribe("STAGE_COMPLETED", self._on_stage_completed)
        
        logger.info(f"JumpScareManager initialized with {len(self._stage_scares)} scares")
    
    def update(self, delta_time: float) -> dict:
        """
        Update jump-scare state.
        
        Args:
            delta_time: Time since last frame
            
        Returns:
            Current jump-scare data for frontend (or empty dict)
        """
        # Cooldown
        if self._cooldown_timer > 0:
            self._cooldown_timer -= delta_time
        
        # Active jump-scare
        if self._is_active:
            self._timer -= delta_time
            if self._timer <= 0:
                self._end_jumpscare()
                return {}
            
            return self._get_scare_data()
        
        return {}
    
    def trigger_scare(self, stage_id: int, trigger_reason: str = "") -> bool:
        """
        Trigger a jump-scare for a specific stage.
        
        Args:
            stage_id: Stage number (1-5)
            trigger_reason: Why the scare was triggered
            
        Returns:
            True if scare was triggered
        """
        if self._cooldown_timer > 0:
            logger.debug(f"Jump-scare blocked by cooldown ({self._cooldown_timer:.1f}s)")
            return False
        
        if self._is_active:
            logger.debug("Jump-scare blocked: another scare is active")
            return False
        
        scare_data = self._stage_scares.get(stage_id)
        if not scare_data:
            logger.warning(f"No jump-scare defined for stage {stage_id}")
            return False
        
        self._is_active = True
        self._current_scare = scare_data
        self._timer = scare_data["duration"]
        self._cooldown_timer = JUMPSCARE_COOLDOWN
        
        logger.warning(
            f"JUMPSCARE: {scare_data['name']} (stage {stage_id}, reason: {trigger_reason})"
        )
        
        self._events.emit(
            GameEvent.JUMPSCARE_TRIGGERED,
            scare_name=scare_data["name"],
            stage_id=stage_id,
            duration=scare_data["duration"],
        )
        
        # Request audio
        self._events.emit(
            "REQUEST_HORROR_AUDIO",
            audio_type=scare_data["audio"],
            volume=1.0,
        )
        
        return True
    
    def trigger_random_scare(self) -> bool:
        """Trigger a random jump-scare (used at high infection)."""
        stage_id = random.choice(list(self._stage_scares.keys()))
        return self.trigger_scare(stage_id, "random_infection")
    
    def _end_jumpscare(self) -> None:
        """End the current jump-scare."""
        scare_name = self._current_scare["name"] if self._current_scare else "Unknown"
        self._is_active = False
        self._current_scare = None
        
        logger.debug(f"Jump-scare ended: {scare_name}")
        self._events.emit(GameEvent.JUMPSCARE_ENDED, scare_name=scare_name)
    
    def _get_scare_data(self) -> dict:
        """Get current jump-scare data for rendering."""
        if not self._current_scare:
            return {}
        
        progress = 1.0 - (self._timer / self._current_scare["duration"])
        
        # Quick flash at start, then fade
        opacity = 1.0
        if progress > 0.3:
            opacity = 1.0 - (progress - 0.3) / 0.7
        if progress < 0.1:
            opacity = progress / 0.1
        
        return {
            "is_active": self._is_active,
            "name": self._current_scare["name"],
            "image": self._current_scare["image"],
            "opacity": round(opacity, 2),
            "remaining": round(self._timer, 2),
        }
    
    # ==================== EVENT HANDLERS ====================
    
    def _on_jumpscare_triggered(self, **kwargs) -> None:
        """Handle external jump-scare request (from boss, etc.)."""
        stage_id = kwargs.get("stage_id", 1)
        reason = kwargs.get("phase", "unknown")
        self.trigger_scare(stage_id, reason)
    
    def _on_stage_completed(self, **kwargs) -> None:
        """Reset cooldown on stage complete."""
        self._cooldown_timer = 0.0
        self._is_active = False
    
    def get_scare_info(self, stage_id: int) -> Optional[dict]:
        """Get info about a stage's jump-scare (for preview)."""
        return self._stage_scares.get(stage_id)
    
    def get_all_scares(self) -> Dict[int, dict]:
        """Get all jump-scare definitions."""
        return self._stage_scares.copy()
    
    def is_active(self) -> bool:
        """Check if a jump-scare is currently active."""
        return self._is_active
    
    def reset(self) -> None:
        """Reset jump-scare system."""
        self._is_active = False
        self._timer = 0.0
        self._current_scare = None
        self._cooldown_timer = 0.0
        logger.debug("JumpScareManager reset")