"""
Boss 1: Infected Helicopter for CONTRA: HỒNG THỦY KÝ SINH.
Stage 1 boss - Military helicopter corrupted by Miasma fungus.
"""

import logging
import random
from typing import Optional, Tuple

from backend.bosses.boss_base import BossBase
from backend.bosses.boss_data import BossDatabase, BossData
from backend.core.event_system import GameEvent

logger = logging.getLogger(__name__)


class Boss1InfectedHelicopter(BossBase):
    """
    Stage 1 Boss: Trực Thăng Nhiễm Nấm
    
    Phase 1 (100%-50% HP):
    - Hovers back and forth across the screen
    - Drops infected soldiers
    - Fires straight rockets
    
    Phase 2 (50%-0% HP):
    - Fungus fully takes over
    - Tentacle rotors strike downward
    - Fires corpse chunks (explosive on impact)
    - Weak point: Rotor hub (exposed every 4 seconds for 2 seconds)
    """
    
    def __init__(self, x: float = 100, y: float = 50) -> None:
        data: BossData = BossDatabase.get_boss_data(1)
        
        super().__init__()
        self.x = x
        self.y = y
        self.width = data.width
        self.height = data.height
        self.hp = data.hp
        self.max_hp = data.hp
        self.total_phases = data.total_phases
        self.boss_name = data.name
        self.stage_id = data.stage_id
        self.score_value = data.score
        self.total_animation_frames = data.animation_frames
        self.animation_fps = data.animation_fps
        self.phase_thresholds = data.phase_thresholds.copy()
        self.guaranteed_drops = data.guaranteed_drops.copy()
        self.random_drops = data.random_drops.copy()
        self.jump_scare_phase = data.jump_scare_phase
        
        # Movement
        self._move_direction: int = 1  # 1=right, -1=left
        self._move_speed: float = 3.0
        self._hover_amplitude: float = 15.0
        self._hover_timer: float = 0.0
        self._hover_frequency: float = 2.0
        
        # Attack timers
        self._drop_soldier_timer: float = 3.0
        self._drop_soldier_interval: float = 3.0
        self._rocket_timer: float = 2.0
        self._rocket_interval: float = 2.0
        self._tentacle_timer: float = 1.5
        self._tentacle_interval: float = 1.5
        
        # Phase 2 specific
        self._corpse_chunk_timer: float = 2.5
        self._corpse_chunk_interval: float = 2.5
        
        logger.info(f"Boss1 '{self.boss_name}' initialized at ({x}, {y})")
    
    def update(self, delta_time: float, player: Optional[object] = None) -> None:
        """Update boss behavior each frame."""
        if not self.is_alive:
            # Death animation
            self._death_animation_timer -= delta_time
            self.update_animation(delta_time)
            if self._death_animation_timer <= 0:
                self.is_active = False
            return
        
        self._player_ref = player
        
        # Intro
        if not self._intro_complete:
            self._intro_timer -= delta_time
            if self._intro_timer <= 0:
                self._intro_complete = True
            return
        
        # Update weak point
        self.update_weak_point(delta_time)
        
        # Movement
        self._update_movement(delta_time)
        
        # Phase-specific behavior
        if self.current_phase == 1:
            self._update_phase1(delta_time)
        elif self.current_phase == 2:
            self._update_phase2(delta_time)
        
        # Update animation
        self.update_animation(delta_time)
    
    def _update_movement(self, delta_time: float) -> None:
        """Update hovering movement."""
        import math
        
        # Horizontal movement
        self.x += self._move_direction * self._move_speed * delta_time * 60
        
        # Reverse at screen edges
        if self.x > 1280 - self.width - 50:
            self._move_direction = -1
        elif self.x < 50:
            self._move_direction = 1
        
        # Hover bob
        self._hover_timer += delta_time
        self.y = 50 + math.sin(self._hover_timer * self._hover_frequency) * self._hover_amplitude
    
    def _update_phase1(self, delta_time: float) -> None:
        """Phase 1: Drop soldiers and fire rockets."""
        # Drop soldiers
        self._drop_soldier_timer -= delta_time
        if self._drop_soldier_timer <= 0:
            self._drop_soldier_timer = self._drop_soldier_interval
            self._drop_soldier()
        
        # Fire rockets
        self._rocket_timer -= delta_time
        if self._rocket_timer <= 0:
            self._rocket_timer = self._rocket_interval
            self._fire_rocket()
        
        # Expose weak point periodically
        if not self._weak_point_on_cooldown and not self.weak_point_active:
            self.expose_weak_point(2.0)
            # Position weak point at rotor hub
            self.weak_point_x = self.x + self.width / 2 - self.weak_point_width / 2
            self.weak_point_y = self.y + 20
    
    def _update_phase2(self, delta_time: float) -> None:
        """Phase 2: Tentacle strikes and corpse chunks."""
        # Tentacle strikes
        self._tentacle_timer -= delta_time
        if self._tentacle_timer <= 0:
            self._tentacle_timer = self._tentacle_interval
            self._tentacle_strike()
        
        # Corpse chunks
        self._corpse_chunk_timer -= delta_time
        if self._corpse_chunk_timer <= 0:
            self._corpse_chunk_timer = self._corpse_chunk_interval
            self._fire_corpse_chunk()
        
        # Weak point exposed less frequently but longer
        if not self._weak_point_on_cooldown and not self.weak_point_active:
            self.expose_weak_point(2.5)
            self.weak_point_x = self.x + self.width / 2 - self.weak_point_width / 2
            self.weak_point_y = self.y + 20
    
    def _drop_soldier(self) -> None:
        """Drop an infected soldier from the helicopter."""
        logger.debug(f"Boss1: Dropping soldier at x={self.x + self.width / 2}")
        self._event_system.emit(
            GameEvent.REQUEST_ENEMY_SPAWN,
            enemy_type="SOLDIER",
            x=self.x + self.width / 2 - 24,
            y=self.y + self.height + 10,
        )
    
    def _fire_rocket(self) -> None:
        """Fire a rocket downward."""
        if not self._player_ref:
            return
        
        logger.debug(f"Boss1: Firing rocket")
        self._event_system.emit(
            "REQUEST_ENEMY_BULLET",
            x=self.x + self.width / 2,
            y=self.y + self.height,
            direction_x=0,
            direction_y=1,  # Straight down
            damage=1,
            enemy_type="BOSS",
            bullet_type="rocket",
        )
    
    def _tentacle_strike(self) -> None:
        """Tentacle rotor strikes downward."""
        logger.debug(f"Boss1: Tentacle strike!")
        
        # Strike at player position or random
        target_x = self._player_ref.get_position()[0] if self._player_ref else 640
        
        self._event_system.emit(
            "REQUEST_ENEMY_ATTACK",
            attack_type="tentacle_strike",
            x=target_x,
            y=self.y + self.height,
            damage=2,
        )
    
    def _fire_corpse_chunk(self) -> None:
        """Fire an explosive corpse chunk."""
        logger.debug(f"Boss1: Firing corpse chunk")
        
        self._event_system.emit(
            "REQUEST_ENEMY_BULLET",
            x=self.x + self.width / 2,
            y=self.y + self.height,
            direction_x=random.uniform(-0.3, 0.3),
            direction_y=1,
            damage=2,
            enemy_type="BOSS",
            bullet_type="corpse_chunk",
            explosion_radius=40,
        )
    
    def take_damage(self, damage: int, hit_x: float, hit_y: float) -> bool:
        """
        Take damage. Only takes full damage on weak point, 
        reduced damage elsewhere.
        
        Args:
            damage: Damage amount
            hit_x, hit_y: Hit position
            
        Returns:
            True if damage was dealt
        """
        if not self.is_alive:
            return False
        
        actual_damage = damage
        
        # Only full damage on weak point
        if self.is_hit_on_weak_point(hit_x, hit_y):
            actual_damage = int(damage * self.get_damage_multiplier())
            logger.info(f"Boss1: Weak point hit! {actual_damage} damage")
        elif self.current_phase == 1:
            # Phase 1: body shots do half damage
            actual_damage = max(1, damage // 2)
        
        self.hp = max(0, self.hp - actual_damage)
        
        logger.debug(
            f"Boss1 HP: {self.hp}/{self.max_hp} "
            f"({self.get_hp_percentage():.0%})"
        )
        
        self._event_system.emit(
            "BOSS_DAMAGED",
            boss_name=self.boss_name,
            damage=actual_damage,
            hp=self.hp,
            max_hp=self.max_hp,
            hit_weak_point=self.is_hit_on_weak_point(hit_x, hit_y)
        )
        
        if self.hp <= 0:
            self.die()
            return True
        
        # Check phase transition
        self.check_phase_transition()
        
        return True
    
    def get_hitbox(self) -> Tuple[float, float, float, float]:
        """Get boss hitbox."""
        return (self.x, self.y, self.width, self.height)