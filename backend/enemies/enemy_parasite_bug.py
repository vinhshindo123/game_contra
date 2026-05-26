"""
Enemy Parasite Bug for CONTRA: HỒNG THỦY KÝ SINH.
Fast flying bug that attaches to player's face. Appears in stages 3, 5.
"""

import logging
from typing import Optional

from backend.config import EnemyType, INFECTION_BUG_FAIL_PENALTY
from backend.enemies.enemy_base import EnemyBase, EnemyState
from backend.enemies.enemy_data import EnemyDatabase, EnemyData

logger = logging.getLogger(__name__)


class EnemyParasiteBug(EnemyBase):
    """
    Parasite Bug - Small fast bug that attacks by latching onto the player.
    
    Behavior:
    - IDLE: Hovering
    - CHASE: Fly directly toward player's face
    - ATTACK: Latch onto player → triggers parasite bug overlay
    - HURT: Stunned mid-air
    - DEATH: Pop/squish
    
    Special: When bug reaches player, it latches onto their face.
    Player must SHAKE gesture to remove it within 2 seconds,
    or take 15% infection damage!
    """
    
    def __init__(
        self,
        x: float = 0,
        y: float = 0,
        target_x: float = 0,
        target_y: float = 0
    ) -> None:
        data: EnemyData = EnemyDatabase.get_enemy_data(EnemyType.PARASITE_BUG)
        
        super().__init__(
            x=x,
            y=y,
            width=data.width,
            height=data.height,
            hp=data.hp,
            max_hp=data.hp,
            damage=0,  # No direct damage, latches instead
            speed=data.speed,
            enemy_type=EnemyType.PARASITE_BUG,
            score_value=data.score,
            animation_fps=data.animation_fps,
            total_animation_frames=data.animation_frames,
            aggro_range=data.aggro_range,
            attack_range=data.attack_range,
            attack_cooldown=data.attack_cooldown,
            drop_table={},  # No drops
        )
        
        self._has_latched: bool = False
        self._target_x: float = target_x
        self._target_y: float = target_y
        self._wobble_amplitude: float = 20.0
        self._wobble_frequency: float = 3.0
        self._wobble_timer: float = 0.0
        
        logger.debug(f"ParasiteBug created at ({x}, {y}), target=({target_x}, {target_y})")
    
    def _update_state_behavior(self, delta_time: float) -> None:
        """Update parasite bug behavior."""
        if not self.is_alive:
            return
        
        can_see = self.can_see_player()
        can_attack = self.can_attack_player()
        
        if self.state == EnemyState.IDLE:
            # Hover with wobble
            self._wobble_timer += delta_time
            import math
            self.y += math.sin(self._wobble_timer * self._wobble_frequency) * self._wobble_amplitude * delta_time
            
            if can_see:
                self._state_machine.force_transition(EnemyState.CHASE)
        
        elif self.state == EnemyState.CHASE:
            if can_attack and not self._has_latched:
                self._state_machine.force_transition(EnemyState.ATTACK)
            elif can_see:
                # Fly directly toward player
                self.move_toward_player(delta_time)
                # Add wobble
                import math
                self._wobble_timer += delta_time
                self.y += math.sin(self._wobble_timer * self._wobble_frequency) * 10 * delta_time
        
        elif self.state == EnemyState.ATTACK:
            if not self._has_latched and self._player_ref:
                # Try to latch onto player
                if self.distance_to_player() < 20:
                    self._latch_onto_player()
                else:
                    self.move_toward_player(delta_time)
        
        elif self.state == EnemyState.HURT:
            self.vx *= 0.8
            self.vy = -2  # Bounce up
            if abs(self.vx) < 0.1:
                self.vx = 0
                self._state_machine.force_transition(EnemyState.CHASE)
        
        elif self.state == EnemyState.DEATH:
            self.vy += 0.3
            self.y += self.vy
            if self.animation_frame >= self.total_animation_frames - 1:
                self.is_active = False
        
        # Auto-die after latching
        if self._has_latched:
            self.is_active = False
            self.is_alive = False
    
    def _latch_onto_player(self) -> None:
        """Latch onto the player's face."""
        if not self._player_ref:
            return
        
        self._has_latched = True
        self.vx = 0
        self.vy = 0
        
        # Trigger parasite bug overlay on player
        self._event_system.emit(
            "REQUEST_PARASITE_BUG_ATTACH",
            player_position=self._player_ref.get_position(),
        )
        
        logger.warning("ParasiteBug latched onto player's face!")
    
    def distance_to_player(self) -> float:
        """Override to use target instead of player reference for spawned bugs."""
        if self._player_ref:
            return super().distance_to_player()
        
        import math
        ex = self.x + self.width / 2
        ey = self.y + self.height / 2
        return math.sqrt((self._target_x - ex)**2 + (self._target_y - ey)**2)