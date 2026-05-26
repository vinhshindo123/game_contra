"""
Death Effect System for CONTRA: HỒNG THỦY KÝ SINH.
Manages visual effects when entities die.
"""

import logging
from typing import List, Optional

from backend.core.event_system import EventSystem, GameEvent

logger = logging.getLogger(__name__)


class DeathEffect:
    """
    Manages death visual effects for all entity types.
    
    Death effect types:
    - PLAYER: Pixel shatter (body breaks into fragments)
    - ENEMY_SMALL: Quick blood burst + fade
    - ENEMY_LARGE: Multi-stage explosion
    - BOSS: Cinematic multi-phase explosion with screen shake
    
    All effects are queued and played with timing offsets.
    """
    
    def __init__(self) -> None:
        self._events = EventSystem()
        
        # Active death effects
        self._effects: List[dict] = []
        
        # Subscribe to events
        self._events.subscribe(GameEvent.PLAYER_DIED, self._on_player_died)
        self._events.subscribe(GameEvent.ENEMY_KILLED, self._on_enemy_killed)
        self._events.subscribe(GameEvent.BOSS_DEFEATED, self._on_boss_defeated)
        
        logger.info("DeathEffect initialized")
    
    def update(self, delta_time: float) -> List[dict]:
        """
        Update death effects.
        
        Args:
            delta_time: Time since last frame
            
        Returns:
            List of active effect data for rendering
        """
        for effect in self._effects[:]:
            effect["timer"] -= delta_time
            
            if effect["type"] == "pixel_shatter":
                # Update fragment physics
                for fragment in effect["fragments"]:
                    fragment["x"] += fragment["vx"] * delta_time
                    fragment["y"] += fragment["vy"] * delta_time
                    fragment["vy"] += 300 * delta_time  # Gravity
                    fragment["rotation"] += fragment["rotation_speed"] * delta_time
                    fragment["alpha"] = max(0.0, effect["timer"] / effect["duration"])
            
            elif effect["type"] == "boss_explosion":
                # Boss multi-stage explosion
                progress = 1.0 - (effect["timer"] / effect["duration"])
                effect["radius"] = progress * effect["max_radius"]
                effect["screen_shake"] = max(0, 10 - progress * 10)
            
            # Remove expired
            if effect["timer"] <= 0:
                self._effects.remove(effect)
        
        return self._get_render_data()
    
    def create_player_death(self, x: float, y: float) -> None:
        """
        Create pixel shatter effect for player death.
        
        Args:
            x, y: Death position
        """
        import random
        
        fragments = []
        for _ in range(20):
            angle = random.uniform(0, 2 * 3.14159)
            speed = random.uniform(50, 200)
            
            fragment = {
                "x": x,
                "y": y,
                "vx": 3.14159 * 2 * speed,  # Will be multiplied by cos(angle)
                "vy": speed * 0.7,
                "size": random.uniform(3, 10),
                "color": random.choice(["#ff0000", "#8B0000", "#ff4444", "#ffffff"]),
                "rotation": random.uniform(0, 360),
                "rotation_speed": random.uniform(-360, 360),
                "alpha": 1.0,
            }
            
            import math
            fragment["vx"] = math.cos(angle) * speed
            fragment["vy"] = math.sin(angle) * speed - random.uniform(0, 100)
            
            fragments.append(fragment)
        
        effect = {
            "type": "pixel_shatter",
            "x": x,
            "y": y,
            "fragments": fragments,
            "duration": 2.0,
            "timer": 2.0,
        }
        
        self._effects.append(effect)
        
        logger.debug(f"Player death effect at ({x:.0f}, {y:.0f})")
        
        self._events.emit("SCREEN_SHAKE", intensity=8, duration=0.5)
    
    def create_enemy_death(
        self,
        x: float,
        y: float,
        enemy_type: str = "SOLDIER"
    ) -> None:
        """
        Create death effect for an enemy.
        
        Args:
            x, y: Death position
            enemy_type: Type of enemy
        """
        effect = {
            "type": "enemy_death",
            "x": x,
            "y": y,
            "enemy_type": enemy_type,
            "duration": 0.8,
            "timer": 0.8,
            "flash_color": "#ff0000" if enemy_type != "PARASITE_BUG" else "#00ff00",
        }
        
        self._effects.append(effect)
    
    def create_boss_death(
        self,
        x: float,
        y: float,
        boss_name: str = "",
        stage_id: int = 1
    ) -> None:
        """
        Create cinematic boss death explosion.
        
        Args:
            x, y: Boss center position
            boss_name: Boss name for logging
            stage_id: Stage number
        """
        effect = {
            "type": "boss_explosion",
            "x": x,
            "y": y,
            "boss_name": boss_name,
            "stage_id": stage_id,
            "duration": 5.0,
            "timer": 5.0,
            "max_radius": 500,
            "radius": 0,
            "screen_shake": 10,
            "explosion_stages": [
                {"time": 0.0, "description": "Initial flash"},
                {"time": 0.5, "description": "First explosion"},
                {"time": 1.5, "description": "Secondary explosions"},
                {"time": 3.0, "description": "Falling debris"},
                {"time": 4.5, "description": "Final flash"},
            ],
        }
        
        self._effects.append(effect)
        
        logger.info(f"Boss death effect: {boss_name}")
        
        self._events.emit("SCREEN_SHAKE", intensity=15, duration=2.0)
    
    def _get_render_data(self) -> List[dict]:
        """Get render data for all active effects."""
        return [
            {
                "type": e["type"],
                "x": round(e["x"], 1),
                "y": round(e["y"], 1),
                "timer": round(e["timer"], 2),
                "duration": e["duration"],
                "fragments": e.get("fragments", []),
                "radius": round(e.get("radius", 0), 1),
                "screen_shake": round(e.get("screen_shake", 0), 1),
                "enemy_type": e.get("enemy_type", ""),
                "boss_name": e.get("boss_name", ""),
            }
            for e in self._effects
        ]
    
    # ==================== EVENT HANDLERS ====================
    
    def _on_player_died(self, **kwargs) -> None:
        """Player death effect."""
        pos = kwargs.get("position", (320, 400))
        self.create_player_death(pos[0], pos[1])
    
    def _on_enemy_killed(self, **kwargs) -> None:
        """Enemy death effect."""
        pos = kwargs.get("position", (0, 0))
        enemy_type = kwargs.get("enemy_type", "SOLDIER")
        self.create_enemy_death(pos[0], pos[1], enemy_type)
    
    def _on_boss_defeated(self, **kwargs) -> None:
        """Boss death effect."""
        pos = kwargs.get("position", (640, 300))
        boss_name = kwargs.get("boss_name", "Unknown Boss")
        stage_id = kwargs.get("stage_id", 1)
        self.create_boss_death(pos[0], pos[1], boss_name, stage_id)
    
    def get_active_count(self) -> int:
        """Get number of active effects."""
        return len(self._effects)
    
    def clear(self) -> None:
        """Clear all effects."""
        self._effects.clear()
        logger.debug("DeathEffect cleared")
    
    def reset(self) -> None:
        """Reset death effect system."""
        self.clear()
        logger.debug("DeathEffect reset")