"""
Enemy Soldier for CONTRA: HỒNG THỦY KÝ SINH.
Basic enemy with gun attack. Appears in stages 1, 2, 4, 5.
"""

import logging
from typing import Optional

from backend.config import EnemyType
from backend.enemies.enemy_base import EnemyBase, EnemyState
from backend.enemies.enemy_data import EnemyDatabase, EnemyData

logger = logging.getLogger(__name__)


class EnemySoldier(EnemyBase):
    """
    Red Talon Soldier - Basic infantry unit.
    
    Behavior:
    - IDLE: Stand still (brief)
    - PATROL: Walk between patrol bounds
    - CHASE: Move toward player when in aggro range
    - ATTACK: Stop and fire bullet toward player
    - HURT: Knockback, brief stun
    - DEATH: Fall and die
    """
    
    def __init__(
        self,
        x: float = 0,
        y: float = 0,
        patrol_left: float = 0,
        patrol_right: float = 0
    ) -> None:
        # Load stats from database
        data: EnemyData = EnemyDatabase.get_enemy_data(EnemyType.SOLDIER)
        
        super().__init__(
            x=x,
            y=y,
            width=data.width,
            height=data.height,
            hp=data.hp,
            max_hp=data.hp,
            damage=data.damage,
            speed=data.speed,
            enemy_type=EnemyType.SOLDIER,
            score_value=data.score,
            animation_fps=data.animation_fps,
            total_animation_frames=data.animation_frames,
            aggro_range=data.aggro_range,
            attack_range=data.attack_range,
            attack_cooldown=data.attack_cooldown,
            drop_table=data.drop_table.copy(),
        )
        
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        self._can_shoot: bool = False
        
        logger.debug(f"Soldier created at ({x}, {y})")
    
    def _update_state_behavior(self, delta_time: float) -> None:
        """Update soldier behavior based on state."""
        if not self.is_alive:
            return
        
        can_see = self.can_see_player()
        can_attack = self.can_attack_player()
        
        # State transitions
        if self.state == EnemyState.IDLE:
            if can_attack and self._attack_timer <= 0:
                self._state_machine.force_transition(EnemyState.ATTACK)
            elif can_see:
                self._state_machine.force_transition(EnemyState.CHASE)
            elif self.patrol_left != self.patrol_right:
                self._state_machine.force_transition(EnemyState.PATROL)
        
        elif self.state == EnemyState.PATROL:
            if can_attack and self._attack_timer <= 0:
                self._state_machine.force_transition(EnemyState.ATTACK)
            elif can_see:
                self._state_machine.force_transition(EnemyState.CHASE)
            else:
                self.patrol(delta_time)
        
        elif self.state == EnemyState.CHASE:
            if can_attack and self._attack_timer <= 0:
                self._state_machine.force_transition(EnemyState.ATTACK)
            elif can_see:
                self.move_toward_player(delta_time)
            else:
                self._state_machine.force_transition(EnemyState.PATROL)
        
        elif self.state == EnemyState.ATTACK:
            self.vx = 0  # Stop to shoot
            if self._attack_timer <= 0:
                self._shoot_at_player()
                self._attack_timer = self.attack_cooldown
            # Transition back after attack
            if not can_see:
                self._state_machine.force_transition(EnemyState.PATROL)
            elif not can_attack:
                self._state_machine.force_transition(EnemyState.CHASE)
        
        elif self.state == EnemyState.HURT:
            # Brief stun, then return to appropriate state
            self.vx *= 0.9  # Decelerate
            if abs(self.vx) < 0.1:
                self.vx = 0
                self._state_machine.force_transition(EnemyState.CHASE if can_see else EnemyState.PATROL)
        
        elif self.state == EnemyState.DEATH:
            self.vx = 0
            self.vy += 0.3  # Gravity
            self.y += self.vy
            # Death animation completes
            if self.animation_frame >= self.total_animation_frames - 1:
                self.is_active = False
    
    def _shoot_at_player(self) -> None:
        """Fire a bullet toward the player."""
        if not self._player_ref:
            return
        
        # Calculate aim direction
        dx, dy = self.direction_to_player()
        
        # Emit bullet spawn event
        self._event_system.emit(
            "REQUEST_ENEMY_BULLET",
            x=self.x + self.width / 2,
            y=self.y + self.height / 2,
            direction_x=dx,
            direction_y=dy,
            damage=self.damage,
            enemy_type=self.enemy_type.name,
        )
        
        logger.debug(f"Soldier shot at player: dir=({dx:.2f}, {dy:.2f})")