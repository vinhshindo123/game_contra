"""
Enemy Spider Bot for CONTRA: HỒNG THỦY KÝ SINH.
Fast robot spider that crawls on walls and jumps at player.
Appears in stages 2, 4.
"""

import logging
import random
from typing import Optional

from backend.config import EnemyType
from backend.enemies.enemy_base import EnemyBase, EnemyState
from backend.enemies.enemy_data import EnemyDatabase, EnemyData

logger = logging.getLogger(__name__)


class EnemySpiderBot(EnemyBase):
    """
    Spider Bot - Fast mechanical spider with wall-crawling ability.
    
    Behavior:
    - IDLE: Hanging from ceiling/wall
    - PATROL: Crawl along surfaces
    - CHASE: Jump toward player
    - ATTACK: Lunge at player
    - HURT: Stunned, sparks
    - DEATH: Explode
    """
    
    def __init__(
        self,
        x: float = 0,
        y: float = 0,
        on_ceiling: bool = False
    ) -> None:
        data: EnemyData = EnemyDatabase.get_enemy_data(EnemyType.SPIDER_BOT)
        
        super().__init__(
            x=x,
            y=y,
            width=data.width,
            height=data.height,
            hp=data.hp,
            max_hp=data.hp,
            damage=data.damage,
            speed=data.speed,
            enemy_type=EnemyType.SPIDER_BOT,
            score_value=data.score,
            animation_fps=data.animation_fps,
            total_animation_frames=data.animation_frames,
            aggro_range=data.aggro_range,
            attack_range=data.attack_range,
            attack_cooldown=data.attack_cooldown,
            drop_table=data.drop_table.copy(),
        )
        
        self.on_ceiling: bool = on_ceiling
        self._jump_charge: float = 0.0
        self._jump_charge_time: float = 0.5  # Seconds to charge jump
        self._is_charging: bool = False
        
        logger.debug(f"SpiderBot created at ({x}, {y}), ceiling={on_ceiling}")
    
    def _update_state_behavior(self, delta_time: float) -> None:
        """Update spider bot behavior."""
        if not self.is_alive:
            return
        
        can_see = self.can_see_player()
        can_attack = self.can_attack_player()
        
        if self.state == EnemyState.IDLE:
            # Hang from ceiling, occasional twitch
            if can_see:
                self._state_machine.force_transition(EnemyState.CHASE)
        
        elif self.state == EnemyState.PATROL:
            # Crawl along ceiling
            self.x += self.speed * 0.5 * delta_time * 60
            if can_see:
                self._state_machine.force_transition(EnemyState.CHASE)
        
        elif self.state == EnemyState.CHASE:
            if can_attack and self._attack_timer <= 0:
                self._state_machine.force_transition(EnemyState.ATTACK)
            else:
                # Move toward player position horizontally
                if self._player_ref:
                    px, _ = self._player_ref.get_position()
                    self.facing_right = px > self.x
                    dx = 1 if px > self.x else -1
                    self.x += dx * self.speed * delta_time * 60
        
        elif self.state == EnemyState.ATTACK:
            if self._attack_timer <= 0:
                self._lunge_at_player()
                self._attack_timer = self.attack_cooldown
            elif not can_see:
                self._state_machine.force_transition(EnemyState.CHASE)
        
        elif self.state == EnemyState.HURT:
            self.vx *= 0.85
            if abs(self.vx) < 0.1:
                self.vx = 0
                self._state_machine.force_transition(
                    EnemyState.CHASE if can_see else EnemyState.IDLE
                )
        
        elif self.state == EnemyState.DEATH:
            self.vy += 0.5  # Fall faster
            self.y += self.vy
            if self.animation_frame >= self.total_animation_frames - 1:
                self._event_system.emit(
                    "REQUEST_EXPLOSION",
                    x=self.x + self.width / 2,
                    y=self.y + self.height / 2,
                    radius=40
                )
                self.is_active = False
    
    def _lunge_at_player(self) -> None:
        """Lunge attack toward player."""
        if not self._player_ref:
            return
        
        dx, dy = self.direction_to_player()
        lunge_speed = self.speed * 2.5
        
        self.vx = dx * lunge_speed
        self.vy = dy * lunge_speed - 3  # Slight upward arc
        
        logger.debug(f"SpiderBot lunged! velocity=({self.vx:.1f}, {self.vy:.1f})")