"""
Enemy Whisperer for CONTRA: HỒNG THỦY KÝ SINH.
Stationary enemy that increases infection through psychic waves.
Appears in stage 2 only.
"""

import logging
from typing import Optional

from backend.config import EnemyType
from backend.enemies.enemy_base import EnemyBase, EnemyState
from backend.enemies.enemy_data import EnemyDatabase, EnemyData

logger = logging.getLogger(__name__)


class EnemyWhisperer(EnemyBase):
    """
    Whisperer - Faceless creature that attacks with psychic waves.
    
    Behavior:
    - IDLE: Swaying silently
    - CHASE: Turn toward player
    - ATTACK: Emit psychic wave that increases infection
    - HURT: Stagger
    - DEATH: Silent collapse
    
    Special: Standing within 250px of a Whisperer increases infection by 2%/second!
    """
    
    def __init__(
        self,
        x: float = 0,
        y: float = 0
    ) -> None:
        data: EnemyData = EnemyDatabase.get_enemy_data(EnemyType.WHISPERER)
        
        super().__init__(
            x=x,
            y=y,
            width=data.width,
            height=data.height,
            hp=data.hp,
            max_hp=data.hp,
            damage=0,  # No direct damage
            speed=data.speed,
            enemy_type=EnemyType.WHISPERER,
            score_value=data.score,
            animation_fps=data.animation_fps,
            total_animation_frames=data.animation_frames,
            aggro_range=data.aggro_range,
            attack_range=data.attack_range,
            attack_cooldown=data.attack_cooldown,
            drop_table=data.drop_table.copy(),
        )
        
        self._wave_active: bool = False
        self._wave_timer: float = 0.0
        self._wave_duration: float = 3.0
        self._infection_per_second: float = 2.0
        
        # Whisperer is stationary
        self.speed = 0.5
        
        logger.debug(f"Whisperer created at ({x}, {y})")
    
    def _update_state_behavior(self, delta_time: float) -> None:
        """Update whisperer behavior."""
        if not self.is_alive:
            return
        
        can_see = self.can_see_player()
        can_attack = self.can_attack_player()
        
        if self.state == EnemyState.IDLE:
            if can_see:
                self._state_machine.force_transition(EnemyState.CHASE)
        
        elif self.state == EnemyState.CHASE:
            # Turn toward player but move slowly
            if self._player_ref:
                px, _ = self._player_ref.get_position()
                self.facing_right = px > self.x
            
            if can_attack and self._attack_timer <= 0:
                self._state_machine.force_transition(EnemyState.ATTACK)
        
        elif self.state == EnemyState.ATTACK:
            self.vx = 0
            if self._attack_timer <= 0:
                self._start_wave()
                self._attack_timer = self.attack_cooldown
            else:
                # Apply infection while player is in range
                self._apply_infection_aura(delta_time)
            
            if not can_attack:
                self._stop_wave()
                self._state_machine.force_transition(EnemyState.CHASE)
        
        elif self.state == EnemyState.HURT:
            self.vx *= 0.9
            if abs(self.vx) < 0.1:
                self.vx = 0
                self._state_machine.force_transition(EnemyState.CHASE)
        
        elif self.state == EnemyState.DEATH:
            self._stop_wave()
            self.vy += 0.3
            self.y += self.vy
            if self.animation_frame >= self.total_animation_frames - 1:
                self.is_active = False
    
    def _start_wave(self) -> None:
        """Start emitting psychic wave."""
        self._wave_active = True
        self._wave_timer = self._wave_duration
        self._event_system.emit(
            "WHISPERER_WAVE_START",
            x=self.x + self.width / 2,
            y=self.y + self.height / 2,
        )
        logger.debug(f"Whisperer wave started at ({self.x:.0f}, {self.y:.0f})")
    
    def _stop_wave(self) -> None:
        """Stop psychic wave."""
        self._wave_active = False
        self._wave_timer = 0.0
        self._event_system.emit("WHISPERER_WAVE_END")
    
    def _apply_infection_aura(self, delta_time: float) -> None:
        """Apply infection to player if in range."""
        if not self._player_ref or not self._wave_active:
            return
        
        dist = self.distance_to_player()
        if dist <= self.attack_range:
            # Infection amount proportional to proximity
            proximity_factor = 1.0 - (dist / self.attack_range)
            infection_amount = self._infection_per_second * proximity_factor * delta_time
            
            self._event_system.emit(
                "REQUEST_INFECTION_INCREASE",
                amount=infection_amount,
                reason="whisperer_wave"
            )
            
            logger.debug(f"Whisperer wave: +{infection_amount:.2f} infection")