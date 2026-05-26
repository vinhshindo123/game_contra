"""
Hallucination System for CONTRA: HỒNG THỦY KÝ SINH.
Spawns fake enemies and audio illusions at infection stage 2+.
"""

import logging
import random
from dataclasses import dataclass
from typing import List, Optional

from backend.config import (
    InfectionStage,
    HALLUCINATION_SPAWN_INTERVAL,
    HALLUCINATION_LIFETIME,
    HALLUCINATION_SPAWN_CHANCE,
)
from backend.core.event_system import EventSystem, GameEvent

logger = logging.getLogger(__name__)


@dataclass
class Hallucination:
    """A fake enemy or visual illusion."""
    x: float
    y: float
    enemy_type: str = "SOLDIER"
    lifetime: float = HALLUCINATION_LIFETIME
    is_active: bool = True
    is_audio_only: bool = False
    audio_type: str = ""
    opacity: float = 1.0
    
    def update(self, delta_time: float) -> None:
        """Update hallucination lifetime."""
        self.lifetime -= delta_time
        if self.lifetime <= 0:
            self.is_active = False
        # Fade out at end
        if self.lifetime < 0.5:
            self.opacity = self.lifetime / 0.5


class HallucinationSpawner:
    """
    Manages hallucinations at infection stage 2+.
    
    Hallucination types:
    - FAKE ENEMIES: Visual-only enemies that disappear when shot
    - AUDIO WHISPERS: Random whisper sounds with no source
    - WALL BLEEDING: Visual effect (handled by BloodSplatter)
    - SHADOW FIGURES: Brief dark shapes at edge of screen
    - FAKE ITEMS: Items that disappear when approached
    """
    
    def __init__(self) -> None:
        self._events = EventSystem()
        
        # Active hallucinations
        self._hallucinations: List[Hallucination] = []
        self._max_hallucinations: int = 5
        
        # Spawn timer
        self._spawn_timer: float = HALLUCINATION_SPAWN_INTERVAL
        
        # Current infection stage
        self._infection_stage: InfectionStage = InfectionStage.CLEAN
        self._is_active: bool = False
        
        # Player position reference
        self._player_x: float = 0.0
        self._player_y: float = 0.0
        
        # Screen bounds
        self._screen_width: int = 1280
        self._screen_height: int = 720
        
        # Subscribe to events
        self._events.subscribe(GameEvent.INFECTION_STAGE_CHANGED, self._on_infection_changed)
        self._events.subscribe(GameEvent.HALLUCINATION_DESTROYED, self._on_hallucination_destroyed)
        
        logger.info("HallucinationSpawner initialized")
    
    def update(self, delta_time: float, player_x: float = 0, player_y: float = 0) -> List[dict]:
        """
        Update hallucinations and spawn new ones.
        
        Args:
            delta_time: Time since last frame
            player_x, player_y: Player position for spawn positioning
            
        Returns:
            List of active hallucination data for rendering
        """
        self._player_x = player_x
        self._player_y = player_y
        
        if not self._is_active:
            return []
        
        # Spawn timer
        self._spawn_timer -= delta_time
        if self._spawn_timer <= 0:
            self._spawn_timer = HALLUCINATION_SPAWN_INTERVAL
            self._try_spawn()
        
        # Update active hallucinations
        for hall in self._hallucinations[:]:
            hall.update(delta_time)
            if not hall.is_active:
                self._hallucinations.remove(hall)
        
        return self._get_render_data()
    
    def _try_spawn(self) -> None:
        """Attempt to spawn a hallucination."""
        if len(self._hallucinations) >= self._max_hallucinations:
            return
        
        if random.random() > HALLUCINATION_SPAWN_CHANCE:
            return
        
        # Choose hallucination type
        spawn_type = random.choice([
            "fake_enemy",
            "audio_whisper",
            "shadow_figure",
            "fake_item",
        ])
        
        if spawn_type == "fake_enemy":
            self._spawn_fake_enemy()
        elif spawn_type == "audio_whisper":
            self._spawn_audio_whisper()
        elif spawn_type == "shadow_figure":
            self._spawn_shadow_figure()
        elif spawn_type == "fake_item":
            self._spawn_fake_item()
    
    def _spawn_fake_enemy(self) -> None:
        """Spawn a visual-only fake enemy near the player."""
        # Spawn ahead of player movement direction
        spawn_x = self._player_x + random.uniform(100, 400) * random.choice([-1, 1])
        spawn_y = random.uniform(400, 600)
        
        # Clamp to screen
        spawn_x = max(50, min(self._screen_width - 50, spawn_x))
        
        enemy_types = ["SOLDIER", "ZOMBIE", "SPIDER_BOT", "WHISPERER"]
        enemy_type = random.choice(enemy_types)
        
        hall = Hallucination(
            x=spawn_x,
            y=spawn_y,
            enemy_type=enemy_type,
            lifetime=random.uniform(HALLUCINATION_LIFETIME * 0.7, HALLUCINATION_LIFETIME * 1.3),
        )
        
        self._hallucinations.append(hall)
        
        logger.debug(f"Fake enemy spawned: {enemy_type} at ({spawn_x:.0f}, {spawn_y:.0f})")
        self._events.emit(GameEvent.HALLUCINATION_SPAWNED, enemy_type=enemy_type)
    
    def _spawn_audio_whisper(self) -> None:
        """Spawn an audio-only hallucination."""
        whisper_type = random.choice(["whisper_01", "whisper_02", "footsteps", "scratch_metal"])
        
        hall = Hallucination(
            x=0, y=0,
            is_audio_only=True,
            audio_type=whisper_type,
            lifetime=random.uniform(1.0, 3.0),
        )
        
        self._hallucinations.append(hall)
        
        # Request audio playback
        self._events.emit("REQUEST_HORROR_AUDIO", audio_type=whisper_type, volume=0.4)
        
        logger.debug(f"Audio hallucination: {whisper_type}")
    
    def _spawn_shadow_figure(self) -> None:
        """Spawn a brief shadow figure at screen edge."""
        spawn_x = random.choice([-20, self._screen_width + 20])
        spawn_y = random.uniform(200, 500)
        
        hall = Hallucination(
            x=spawn_x,
            y=spawn_y,
            enemy_type="SHADOW",
            lifetime=random.uniform(0.5, 1.5),
        )
        
        self._hallucinations.append(hall)
        logger.debug(f"Shadow figure at ({spawn_x:.0f}, {spawn_y:.0f})")
    
    def _spawn_fake_item(self) -> None:
        """Spawn a fake item that disappears when approached."""
        # Spawn at a random position ahead of player
        spawn_x = self._player_x + random.uniform(100, 300)
        spawn_y = random.uniform(300, 500)
        
        hall = Hallucination(
            x=spawn_x,
            y=spawn_y,
            enemy_type="FAKE_ITEM",
            lifetime=random.uniform(3.0, 6.0),
        )
        
        self._hallucinations.append(hall)
        logger.debug(f"Fake item at ({spawn_x:.0f}, {spawn_y:.0f})")
    
    def _get_render_data(self) -> List[dict]:
        """Get render data for all active hallucinations."""
        return [
            {
                "x": round(h.x, 1),
                "y": round(h.y, 1),
                "enemy_type": h.enemy_type,
                "opacity": round(h.opacity, 2),
                "is_audio_only": h.is_audio_only,
                "audio_type": h.audio_type,
                "lifetime": round(h.lifetime, 2),
            }
            for h in self._hallucinations if h.is_active
        ]
    
    def destroy_nearest(self, x: float, y: float, radius: float = 100) -> bool:
        """
        Destroy the nearest hallucination to a point (player shooting it).
        
        Args:
            x, y: Center point
            radius: Search radius
            
        Returns:
            True if a hallucination was destroyed
        """
        import math
        
        nearest = None
        nearest_dist = radius
        
        for hall in self._hallucinations:
            if not hall.is_active or hall.is_audio_only:
                continue
            dist = math.sqrt((hall.x - x)**2 + (hall.y - y)**2)
            if dist < nearest_dist:
                nearest_dist = dist
                nearest = hall
        
        if nearest:
            nearest.is_active = False
            logger.debug(f"Hallucination destroyed at ({nearest.x:.0f}, {nearest.y:.0f})")
            self._events.emit(GameEvent.HALLUCINATION_DESTROYED)
            return True
        
        return False
    
    # ==================== EVENT HANDLERS ====================
    
    def _on_infection_changed(self, **kwargs) -> None:
        """Enable/disable hallucinations based on infection."""
        new_stage = kwargs.get("new_stage")
        if new_stage and new_stage.value >= 2:
            self._is_active = True
            self._infection_stage = new_stage
            self._spawn_timer = HALLUCINATION_SPAWN_INTERVAL / 2
            logger.warning(f"Hallucinations activated at stage {new_stage.value}")
            
            self._events.emit(GameEvent.HALLUCINATION_STARTED)
        else:
            self._is_active = False
            self._hallucinations.clear()
            logger.debug("Hallucinations deactivated")
            
            self._events.emit(GameEvent.HALLUCINATION_ENDED)
    
    def _on_hallucination_destroyed(self, **kwargs) -> None:
        """Handle hallucination destroyed by tear gesture."""
        # Destroy all hallucinations
        count = len(self._hallucinations)
        self._hallucinations.clear()
        logger.info(f"All {count} hallucinations destroyed by tear gesture!")
    
    def get_active_count(self) -> int:
        """Get number of active hallucinations."""
        return len(self._hallucinations)
    
    def reset(self) -> None:
        """Reset hallucination system."""
        self._hallucinations.clear()
        self._is_active = False
        self._spawn_timer = HALLUCINATION_SPAWN_INTERVAL
        logger.debug("HallucinationSpawner reset")