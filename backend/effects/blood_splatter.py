"""
Blood Splatter Effect for CONTRA: HỒNG THỦY KÝ SINH.
Particle-based blood splatter system for combat and horror.
"""

import logging
import random
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from backend.core.event_system import EventSystem, GameEvent

logger = logging.getLogger(__name__)


@dataclass
class BloodParticle:
    """Single blood particle."""
    x: float
    y: float
    vx: float
    vy: float
    size: float = 3.0          # Particle radius
    lifetime: float = 1.0       # Seconds
    max_lifetime: float = 1.0
    color: str = "#8B0000"      # Dark red
    gravity: float = 200.0      # Pixels/sec²
    is_active: bool = True
    rotation: float = 0.0
    rotation_speed: float = 0.0
    
    def update(self, delta_time: float) -> None:
        """Update particle physics."""
        if not self.is_active:
            return
        
        self.x += self.vx * delta_time
        self.y += self.vy * delta_time
        self.vy += self.gravity * delta_time
        
        self.lifetime -= delta_time
        if self.lifetime <= 0:
            self.is_active = False
        
        self.rotation += self.rotation_speed * delta_time
    
    def get_alpha(self) -> float:
        """Get alpha based on remaining lifetime."""
        return max(0.0, self.lifetime / self.max_lifetime)


class BloodSplatter:
    """
    Particle-based blood splatter system.
    
    Triggers:
    - Enemy killed → small splatter at death position
    - Player hit → medium splatter
    - Boss damaged → large splatter
    - Boss death → HUGE splatter
    - Environmental (wall bleeding in stage 2+)
    
    Blood types:
    - Red: Human/soldier blood
    - Dark red/purple: Infected blood
    - Black: Boss blood
    - Green: Parasite bug blood
    """
    
    def __init__(self, max_particles: int = 500) -> None:
        self._events = EventSystem()
        
        # Particle pool
        self._particles: List[BloodParticle] = []
        self._max_particles: int = max_particles
        
        # Wall bleeding (stage 2+)
        self._wall_bleed_active: bool = False
        self._wall_bleed_positions: List[Tuple[float, float]] = []
        self._wall_bleed_timer: float = 0.0
        
        # Subscribe to events
        self._events.subscribe(GameEvent.ENEMY_KILLED, self._on_enemy_killed)
        self._events.subscribe("BOSS_DAMAGED", self._on_boss_damaged)
        self._events.subscribe(GameEvent.BOSS_DEFEATED, self._on_boss_defeated)
        self._events.subscribe(GameEvent.PLAYER_HIT, self._on_player_hit)
        self._events.subscribe("REQUEST_BLOOD_SPRAY", self._on_blood_spray_requested)
        self._events.subscribe(GameEvent.INFECTION_STAGE_CHANGED, self._on_infection_changed)
        
        logger.info(f"BloodSplatter initialized (max particles={max_particles})")
    
    def update(self, delta_time: float) -> List[dict]:
        """
        Update all blood particles.
        
        Args:
            delta_time: Time since last frame
            
        Returns:
            List of active particle data for rendering
        """
        # Update particles
        for particle in self._particles[:]:
            particle.update(delta_time)
            if not particle.is_active:
                self._particles.remove(particle)
        
        # Wall bleeding (stage 2+)
        if self._wall_bleed_active:
            self._wall_bleed_timer -= delta_time
            if self._wall_bleed_timer <= 0:
                self._wall_bleed_timer = random.uniform(0.5, 2.0)
                for wx, wy in self._wall_bleed_positions:
                    self._spawn_wall_drip(wx, wy)
        
        # Return render data
        return self._get_render_data()
    
    def spawn_blood(
        self,
        x: float,
        y: float,
        amount: int = 10,
        color: str = "#8B0000",
        spread: float = 100.0,
        size_range: Tuple[float, float] = (1.0, 5.0),
        lifetime_range: Tuple[float, float] = (0.5, 1.5)
    ) -> None:
        """
        Spawn blood particles at a position.
        
        Args:
            x, y: Spawn center
            amount: Number of particles
            color: Blood color (hex)
            spread: Velocity spread
            size_range: (min_size, max_size)
            lifetime_range: (min_lifetime, max_lifetime)
        """
        particles_to_add = min(amount, self._max_particles - len(self._particles))
        
        for _ in range(particles_to_add):
            angle = random.uniform(0, 2 * 3.14159)
            speed = random.uniform(spread * 0.3, spread)
            
            particle = BloodParticle(
                x=x + random.uniform(-10, 10),
                y=y + random.uniform(-10, 10),
                vx=3.14159 * 2 * speed,  # Will be multiplied by cos(angle) below
                vy=speed * 0.7,
                size=random.uniform(*size_range),
                lifetime=random.uniform(*lifetime_range),
                color=color,
                rotation=random.uniform(0, 360),
                rotation_speed=random.uniform(-180, 180),
            )
            
            # Apply angle to velocity
            import math
            particle.vx = math.cos(angle) * speed
            particle.vy = math.sin(angle) * speed - random.uniform(0, speed * 0.5)
            
            particle.max_lifetime = particle.lifetime
            
            self._particles.append(particle)
        
        logger.debug(
            f"Blood spawned: {particles_to_add} particles at ({x:.0f}, {y:.0f})"
        )
    
    def _spawn_wall_drip(self, x: float, y: float) -> None:
        """Spawn a wall blood drip."""
        drip = BloodParticle(
            x=x + random.uniform(-5, 5),
            y=y,
            vx=0,
            vy=random.uniform(20, 50),
            size=random.uniform(2, 4),
            lifetime=random.uniform(1.0, 2.0),
            color="#4a0000",  # Dark blood
        )
        drip.max_lifetime = drip.lifetime
        drip.gravity = 50.0  # Slow drip
        self._particles.append(drip)
    
    def _get_render_data(self) -> List[dict]:
        """Get render data for all active particles."""
        return [
            {
                "x": round(p.x, 1),
                "y": round(p.y, 1),
                "size": round(p.size, 1),
                "color": p.color,
                "alpha": round(p.get_alpha(), 2),
                "rotation": round(p.rotation, 1),
            }
            for p in self._particles if p.is_active
        ]
    
    # ==================== EVENT HANDLERS ====================
    
    def _on_enemy_killed(self, **kwargs) -> None:
        """Blood splatter on enemy death."""
        x = kwargs.get("position", (0, 0))[0]
        y = kwargs.get("position", (0, 0))[1]
        enemy_type = kwargs.get("enemy_type", "SOLDIER")
        
        amount = 10
        color = "#8B0000"
        
        if enemy_type == "SPIDER_BOT":
            amount = 8
            color = "#4a0000"  # Dark mechanical blood
        elif enemy_type == "WHISPERER":
            amount = 15
            color = "#2a002a"  # Purple blood
        elif enemy_type == "ZOMBIE":
            amount = 12
            color = "#6b0000"  # Dark red
        elif enemy_type == "PARASITE_BUG":
            amount = 5
            color = "#00ff00"  # Green bug blood
        
        self.spawn_blood(x, y, amount=amount, color=color)
    
    def _on_boss_damaged(self, **kwargs) -> None:
        """Blood on boss hit."""
        boss_name = kwargs.get("boss_name", "")
        amount = 25
        color = "#000000"  # Black boss blood
        self.spawn_blood(640, 300, amount=amount, color=color, spread=150)
    
    def _on_boss_defeated(self, **kwargs) -> None:
        """HUGE blood splatter on boss death."""
        x = kwargs.get("position", (640, 300))[0]
        y = kwargs.get("position", (640, 300))[1]
        self.spawn_blood(x, y, amount=80, color="#000000", spread=300, size_range=(3, 10), lifetime_range=(1.0, 3.0))
        logger.info("Boss death blood splatter!")
    
    def _on_player_hit(self, **kwargs) -> None:
        """Blood when player is hit."""
        x = kwargs.get("position", (320, 400))[0]
        y = kwargs.get("position", (320, 400))[1]
        self.spawn_blood(x, y, amount=15, color="#ff0000", spread=80)
    
    def _on_blood_spray_requested(self, **kwargs) -> None:
        """External blood spray request."""
        x = kwargs.get("x", 640)
        y = kwargs.get("y", 400)
        amount = kwargs.get("amount", 20)
        self.spawn_blood(x, y, amount=amount, spread=120)
    
    def _on_infection_changed(self, **kwargs) -> None:
        """Enable wall bleeding at stage 2+."""
        new_stage = kwargs.get("new_stage")
        if new_stage and new_stage.value >= 2:
            self._wall_bleed_active = True
            # Random wall positions
            self._wall_bleed_positions = [
                (random.uniform(0, 1280), random.uniform(0, 300))
                for _ in range(5)
            ]
            logger.debug("Wall bleeding activated")
        else:
            self._wall_bleed_active = False
            self._wall_bleed_positions.clear()
    
    def get_active_count(self) -> int:
        """Get number of active particles."""
        return len(self._particles)
    
    def clear(self) -> None:
        """Clear all particles."""
        self._particles.clear()
        self._wall_bleed_positions.clear()
        logger.debug("BloodSplatter cleared")
    
    def reset(self) -> None:
        """Reset blood system."""
        self.clear()
        self._wall_bleed_active = False
        logger.debug("BloodSplatter reset")