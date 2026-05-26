"""
Parasite Bug Overlay for CONTRA: HỒNG THỦY KÝ SINH.
Visual effect when parasite bugs land on the player's face/screen.
"""

import logging
import random
from typing import List, Optional

from backend.config import (
    PARASITE_BUG_INTERVAL_MIN,
    PARASITE_BUG_INTERVAL_MAX,
    INFECTION_BUG_FAIL_PENALTY,
    GESTURE_SHAKE_OFF_TIME,
)
from backend.core.event_system import EventSystem, GameEvent

logger = logging.getLogger(__name__)


class ParasiteBugOverlay:
    """
    Manages the parasite bug overlay effect.
    
    When a parasite bug latches onto the player:
    - Bug silhouette appears crawling on screen
    - Player has 2 seconds to SHAKE gesture to remove it
    - If not shaken off: +15% infection
    - Multiple bugs can be on screen at once (max 3)
    
    Visual effects:
    - Bug crawling animation
    - Screen edges darken
    - Green/purple tint
    - Bug legs visible at screen edges
    """
    
    def __init__(self) -> None:
        self._events = EventSystem()
        
        # Active bugs
        self._bugs: List[dict] = []
        self._max_bugs: int = 3
        
        # Screen effect intensity
        self._overlay_intensity: float = 0.0
        self._tint_color: str = "#220022"
        self._edge_darkness: float = 0.0
        
        # Random spawn timer (when infection high)
        self._random_timer: float = 10.0
        
        # Subscribe to events
        self._events.subscribe(GameEvent.PARASITE_BUG_APPEARED, self._on_bug_appeared)
        self._events.subscribe(GameEvent.PARASITE_BUG_SHAKEN_OFF, self._on_bug_shaken_off)
        self._events.subscribe(GameEvent.PARASITE_BUG_FAILED, self._on_bug_failed)
        self._events.subscribe("REQUEST_PARASITE_BUG_ATTACH", self._on_bug_attach_request)
        self._events.subscribe(GameEvent.INFECTION_STAGE_CHANGED, self._on_infection_changed)
        
        logger.info("ParasiteBugOverlay initialized")
    
    def update(self, delta_time: float) -> dict:
        """
        Update parasite bug overlay.
        
        Args:
            delta_time: Time since last frame
            
        Returns:
            Current overlay data for frontend
        """
        # Update active bugs (animate crawling)
        for bug in self._bugs[:]:
            bug["timer"] -= delta_time
            
            # Bug crawls across screen
            bug["x"] += bug["vx"] * delta_time * 60
            bug["y"] += bug["vy"] * delta_time * 60
            
            # Bounce off screen edges
            if bug["x"] < 20 or bug["x"] > 1260:
                bug["vx"] *= -1
                bug["x"] = max(20, min(1260, bug["x"]))
            if bug["y"] < 20 or bug["y"] > 700:
                bug["vy"] *= -1
                bug["y"] = max(20, min(700, bug["y"]))
            
            # Remove expired bugs
            if bug["timer"] <= 0:
                self._bugs.remove(bug)
                logger.debug("Bug expired: player failed to shake off")
                self._events.emit(
                    GameEvent.PARASITE_BUG_FAILED,
                    infection_penalty=INFECTION_BUG_FAIL_PENALTY
                )
        
        # Random spawn when infection high
        self._random_timer -= delta_time
        if self._random_timer <= 0:
            self._random_timer = random.uniform(
                PARASITE_BUG_INTERVAL_MIN,
                PARASITE_BUG_INTERVAL_MAX
            )
            # Only spawn if bugs active (triggered by infection stage)
        
        # Calculate overlay intensity
        bug_count = len(self._bugs)
        target_intensity = min(1.0, bug_count * 0.35)
        self._overlay_intensity += (target_intensity - self._overlay_intensity) * 0.1
        
        self._edge_darkness = bug_count * 20
        
        return self._get_overlay_data()
    
    def add_bug(self) -> None:
        """Add a parasite bug to the screen."""
        if len(self._bugs) >= self._max_bugs:
            return
        
        bug = {
            "x": random.uniform(100, 1100),
            "y": random.uniform(100, 600),
            "vx": random.uniform(-30, 30),
            "vy": random.uniform(-20, 20),
            "timer": GESTURE_SHAKE_OFF_TIME,
            "size": random.uniform(40, 70),
            "rotation": random.uniform(0, 360),
            "leg_phase": random.uniform(0, 3.14159 * 2),
            "opacity": 1.0,
        }
        
        self._bugs.append(bug)
        
        logger.warning(
            f"Parasite bug on screen! Total: {len(self._bugs)}/{self._max_bugs}"
        )
        
        self._events.emit(GameEvent.PARASITE_BUG_APPEARED, bug_count=len(self._bugs))
    
    def shake_off(self) -> int:
        """
        Shake off all parasite bugs.
        
        Returns:
            Number of bugs removed
        """
        count = len(self._bugs)
        self._bugs.clear()
        
        if count > 0:
            logger.info(f"Shook off {count} parasite bug(s)!")
            self._events.emit(GameEvent.PARASITE_BUG_SHAKEN_OFF, count=count)
        
        return count
    
    def _get_overlay_data(self) -> dict:
        """Get current overlay data for frontend."""
        return {
            "bugs": [
                {
                    "x": round(b["x"], 1),
                    "y": round(b["y"], 1),
                    "size": round(b["size"], 1),
                    "rotation": round(b["rotation"], 1),
                    "opacity": round(b["opacity"], 2),
                    "timer": round(b["timer"], 1),
                }
                for b in self._bugs
            ],
            "overlay_intensity": round(self._overlay_intensity, 2),
            "tint_color": self._tint_color,
            "edge_darkness": round(self._edge_darkness, 1),
            "bug_count": len(self._bugs),
            "is_active": len(self._bugs) > 0,
        }
    
    # ==================== EVENT HANDLERS ====================
    
    def _on_bug_appeared(self, **kwargs) -> None:
        """Handle bug appearance event."""
        self.add_bug()
    
    def _on_bug_shaken_off(self, **kwargs) -> None:
        """Handle bug shaken off."""
        self.shake_off()
    
    def _on_bug_failed(self, **kwargs) -> None:
        """Handle failed shake-off."""
        self._events.emit(
            "REQUEST_INFECTION_INCREASE",
            amount=INFECTION_BUG_FAIL_PENALTY,
            reason="bug_timeout"
        )
    
    def _on_bug_attach_request(self, **kwargs) -> None:
        """External request to attach a bug."""
        self.add_bug()
    
    def _on_infection_changed(self, **kwargs) -> None:
        """Adjust random spawn rate based on infection."""
        new_stage = kwargs.get("new_stage")
        if new_stage and new_stage.value >= 2:
            # Higher infection = more random bugs
            self._random_timer = random.uniform(
                PARASITE_BUG_INTERVAL_MIN * 0.5,
                PARASITE_BUG_INTERVAL_MAX * 0.5,
            )
    
    def get_bug_count(self) -> int:
        """Get current number of active bugs."""
        return len(self._bugs)
    
    def reset(self) -> None:
        """Reset parasite overlay."""
        self._bugs.clear()
        self._overlay_intensity = 0.0
        self._edge_darkness = 0.0
        self._random_timer = 10.0
        logger.debug("ParasiteBugOverlay reset")