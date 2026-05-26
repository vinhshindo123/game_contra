"""
Enemy Zombie for CONTRA: HỒNG THỦY KÝ SINH.
Slow-moving undead that poison on contact. Appears in stages 1, 3.
"""

import logging
from typing import Optional

from backend.config import EnemyType, INFECTION_PER_ENEMY_TOUCH
from backend.enemies.enemy_base import EnemyBase, EnemyState
from backend.core.event_system import GameEvent
from backend.enemies.enemy_data import EnemyDatabase, EnemyData

logger = logging.getLogger(__name__)


class EnemyZombie(EnemyBase):
    """
    Zombie - Reanimated corpse controlled by Miasma fungus.
    
    Behavior:
    - IDLE: Shamble in place
    - PATROL: Walk slowly
    - CHASE: Walk toward player
    - ATTACK: Poison spray at close range
    - HURT: Stagger back
    - DEATH: Disintegrate, may spawn parasite bug
    """
    
    def __init__(
        self,
        x: float = 0,
        y: float = 0
    ) -> None:
        data: EnemyData = EnemyDatabase.get_enemy_data(EnemyType.ZOMBIE)
        
        super().__init__(
            x=x,
            y=y,
            width=data.width,
            height=data.height,
            hp=data.hp,
            max_hp=data.hp,
            damage=data.damage,
            speed=data.speed,
            enemy_type=EnemyType.ZOMBIE,
            score_value=data.score,
            animation_fps=data.animation_fps,
            total_animation_frames=data.animation_frames,
            aggro_range=data.aggro_range,
            attack_range=data.attack_range,
            attack_cooldown=data.attack_cooldown,
            drop_table=data.drop_table.copy(),
        )
        
        self._can_spawn_bug: bool = True  # 50% chance on death
        self._poison_cloud_active: bool = False
        
        logger.debug(f"Zombie created at ({x}, {y})")
    
    def _update_state_behavior(self, delta_time: float) -> None:
        """Update zombie behavior."""
        if not self.is_alive:
            return
        
        can_see = self.can_see_player()
        can_attack = self.can_attack_player()
        
        if self.state == EnemyState.IDLE:
            if can_see:
                self._state_machine.force_transition(EnemyState.CHASE)
        
        elif self.state == EnemyState.PATROL:
            if can_see:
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
            self.vx = 0
            if self._attack_timer <= 0:
                self._poison_spray()
                self._attack_timer = self.attack_cooldown
            if not can_attack:
                self._state_machine.force_transition(EnemyState.CHASE)
        
        elif self.state == EnemyState.HURT:
            self.vx *= 0.8
            if abs(self.vx) < 0.1:
                self.vx = 0
                self._state_machine.force_transition(EnemyState.CHASE)
        
        elif self.state == EnemyState.DEATH:
            # Chance to spawn parasite bug on death
            if self._can_spawn_bug and self.animation_frame >= self.total_animation_frames - 2:
                self._can_spawn_bug = False
                import random
                if random.random() < 0.3:  # 30% chance
                    self._event_system.emit(
                        GameEvent.REQUEST_ENEMY_SPAWN,
                        enemy_type="PARASITE_BUG",
                        x=self.x + self.width / 2,
                        y=self.y + self.height / 2,
                    )
                    logger.debug("Zombie spawned a parasite bug on death!")
            
            self.vy += 0.2
            self.y += self.vy
            if self.animation_frame >= self.total_animation_frames - 1:
                self.is_active = False
    
    def _poison_spray(self) -> None:
        """Spray poison cloud toward player."""
        if not self._player_ref:
            return
        
        dx, _ = self.direction_to_player()
        self.facing_right = dx > 0
        
        # Poison increases player infection if close enough
        if self.distance_to_player() < 60:
            self._event_system.emit(
                GameEvent.INFECTION_CHANGED,
                old_value=0,
                new_value=0,
                reason="zombie_poison"
            )
            logger.debug(f"Zombie poison spray hit player! +{INFECTION_PER_ENEMY_TOUCH} infection")