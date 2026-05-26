"""
Boss 2: Spider Tank for CONTRA: HỒNG THỦY KÝ SINH.
Stage 2 boss - Mechanical spider tank with human faces embedded in its armor.
"""

import logging
import random
import math
from typing import Optional, Tuple, List

from backend.bosses.boss_base import BossBase
from backend.bosses.boss_data import BossDatabase, BossData

logger = logging.getLogger(__name__)


class Boss2SpiderTank(BossBase):
    """
    Stage 2 Boss: Xe Tăng Nhện (Spider Tank)
    
    Phase 1 (100%-66% HP):
    - Walks slowly across the screen on 4 mechanical legs
    - Fires cannon shots from bone barrel
    - Human faces on armor scream, causing minor screen distortion
    
    Phase 2 (66%-33% HP):
    - Moves faster, more aggressive
    - Creates shockwaves by slamming legs
    - Cannon fires explosive rounds
    - Faces begin bleeding
    
    Phase 3 (33%-0% HP):
    - Frenzied attack pattern
    - Rapid cannon fire in spread pattern
    - Continuous shockwaves
    - All faces screaming in unison (audio horror)
    - Weak point: Exposed heart in center (opens between attacks)
    
    Jump-scare Phase 2: Lights flicker, faces stretch toward screen
    """
    
    def __init__(self, x: float = 400, y: float = 300) -> None:
        data: BossData = BossDatabase.get_boss_data(2)
        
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
        self._move_direction: int = 1
        self._move_speed: float = 1.5
        self._leg_cycle: float = 0.0
        self._body_bob: float = 0.0
        
        # Attack timers
        self._cannon_timer: float = 2.0
        self._cannon_interval: float = 2.0
        self._shockwave_timer: float = 4.0
        self._shockwave_interval: float = 4.0
        self._scream_timer: float = 6.0
        self._scream_interval: float = 6.0
        
        # Phase 2-3
        self._cannon_spread_count: int = 3
        self._shockwave_active: bool = False
        self._shockwave_duration: float = 0.5
        self._shockwave_timer_active: float = 0.0
        
        # Weak point: exposed heart
        self._heart_exposed: bool = False
        self._heart_timer: float = 0.0
        self._heart_interval: float = 5.0
        self._heart_duration: float = 2.0
        
        # Leg positions for animation
        self._leg_positions: List[Tuple[float, float]] = [
            (0.2, 1.0), (0.4, 1.0), (0.6, 1.0), (0.8, 1.0)
        ]
        
        logger.info(f"Boss2 '{self.boss_name}' initialized at ({x}, {y})")
    
    def update(self, delta_time: float, player: Optional[object] = None) -> None:
        """Update spider tank behavior."""
        if not self.is_alive:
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
                self._event_system.emit("BOSS_INTRO_COMPLETE", boss_name=self.boss_name)
            return
        
        # Update timers
        self.update_weak_point(delta_time)
        if self._shockwave_active:
            self._shockwave_timer_active -= delta_time
            if self._shockwave_timer_active <= 0:
                self._shockwave_active = False
        
        # Heart exposure
        self._heart_timer -= delta_time
        if self._heart_timer <= 0 and not self._heart_exposed:
            self._expose_heart()
        
        # Movement
        self._update_movement(delta_time)
        
        # Phase-specific behavior
        if self.current_phase == 1:
            self._update_phase1(delta_time)
        elif self.current_phase == 2:
            self._update_phase2(delta_time)
        elif self.current_phase == 3:
            self._update_phase3(delta_time)
        
        # Scream attack
        self._scream_timer -= delta_time
        if self._scream_timer <= 0:
            self._scream_timer = self._scream_interval
            self._scream_attack()
        
        # Update animation
        self.update_animation(delta_time)
    
    def _update_movement(self, delta_time: float) -> None:
        """Update walking movement with leg cycle."""
        # Horizontal movement
        speed_mult = 1.0
        if self.current_phase == 2:
            speed_mult = 1.5
        elif self.current_phase == 3:
            speed_mult = 2.0
        
        self.x += self._move_direction * self._move_speed * speed_mult * delta_time * 60
        
        # Reverse at screen edges
        if self.x > 1000:
            self._move_direction = -1
        elif self.x < 100:
            self._move_direction = 1
        
        # Leg cycling creates body bobbing
        self._leg_cycle += delta_time * 3.0
        self._body_bob = math.sin(self._leg_cycle) * 5.0
    
    def _update_phase1(self, delta_time: float) -> None:
        """Phase 1: Basic cannon fire."""
        self._cannon_timer -= delta_time
        if self._cannon_timer <= 0:
            self._cannon_timer = self._cannon_interval
            self._fire_cannon()
        
        # Shockwave occasionally
        self._shockwave_timer -= delta_time
        if self._shockwave_timer <= 0:
            self._shockwave_timer = self._shockwave_interval
            self._create_shockwave()
    
    def _update_phase2(self, delta_time: float) -> None:
        """Phase 2: Faster attacks, explosive rounds."""
        # Faster cannon fire
        self._cannon_timer -= delta_time
        if self._cannon_timer <= 0:
            self._cannon_timer = self._cannon_interval * 0.7
            self._fire_cannon_explosive()
        
        # More frequent shockwaves
        self._shockwave_timer -= delta_time
        if self._shockwave_timer <= 0:
            self._shockwave_timer = self._shockwave_interval * 0.6
            self._create_shockwave()
    
    def _update_phase3(self, delta_time: float) -> None:
        """Phase 3: Frenzied attacks, spread fire."""
        # Rapid spread fire
        self._cannon_timer -= delta_time
        if self._cannon_timer <= 0:
            self._cannon_timer = self._cannon_interval * 0.4
            self._fire_cannon_spread()
        
        # Continuous shockwaves
        self._shockwave_timer -= delta_time
        if self._shockwave_timer <= 0:
            self._shockwave_timer = self._shockwave_interval * 0.4
            self._create_shockwave()
    
    def _expose_heart(self) -> None:
        """Expose the heart weak point."""
        self._heart_exposed = True
        self._heart_timer = self._heart_duration
        
        # Position weak point at center
        self.expose_weak_point(self._heart_duration)
        self.weak_point_x = self.x + self.width / 2 - self.weak_point_width / 2
        self.weak_point_y = self.y + self.height / 2 - self.weak_point_height / 2
        
        logger.debug(f"Boss2: Heart exposed at ({self.weak_point_x:.0f}, {self.weak_point_y:.0f})")
    
    def _fire_cannon(self) -> None:
        """Fire a single cannon shot toward player."""
        if not self._player_ref:
            return
        
        px, py = self._player_ref.get_center()
        bx = self.x + self.width / 2
        by = self.y + 30
        
        dx = px - bx
        dy = py - by
        dist = math.sqrt(dx**2 + dy**2)
        if dist > 0:
            dx, dy = dx / dist, dy / dist
        
        logger.debug(f"Boss2: Cannon shot toward ({dx:.2f}, {dy:.2f})")
        self._event_system.emit(
            "REQUEST_ENEMY_BULLET",
            x=bx, y=by,
            direction_x=dx, direction_y=dy,
            damage=1,
            enemy_type="BOSS",
            bullet_type="cannon_ball",
            speed=6.0,
        )
    
    def _fire_cannon_explosive(self) -> None:
        """Fire an explosive cannon round."""
        if not self._player_ref:
            return
        
        px, py = self._player_ref.get_center()
        bx = self.x + self.width / 2
        by = self.y + 30
        
        dx = px - bx
        dy = py - by
        dist = math.sqrt(dx**2 + dy**2)
        if dist > 0:
            dx, dy = dx / dist, dy / dist
        
        logger.debug(f"Boss2: Explosive cannon shot!")
        self._event_system.emit(
            "REQUEST_ENEMY_BULLET",
            x=bx, y=by,
            direction_x=dx, direction_y=dy,
            damage=2,
            enemy_type="BOSS",
            bullet_type="explosive_round",
            explosion_radius=50,
            speed=5.0,
        )
    
    def _fire_cannon_spread(self) -> None:
        """Fire cannon in spread pattern."""
        if not self._player_ref:
            return
        
        bx = self.x + self.width / 2
        by = self.y + 30
        
        # Fire 3 shots in a spread
        for angle_offset in [-15, 0, 15]:
            px, py = self._player_ref.get_center()
            dx = px - bx
            dy = py - by
            dist = math.sqrt(dx**2 + dy**2)
            if dist > 0:
                base_angle = math.atan2(dy, dx)
                spread_angle = base_angle + math.radians(angle_offset)
                dx = math.cos(spread_angle)
                dy = math.sin(spread_angle)
            
            self._event_system.emit(
                "REQUEST_ENEMY_BULLET",
                x=bx, y=by,
                direction_x=dx, direction_y=dy,
                damage=1,
                enemy_type="BOSS",
                bullet_type="cannon_spread",
                speed=7.0,
            )
        
        logger.debug(f"Boss2: Cannon spread - 3 shots!")
    
    def _create_shockwave(self) -> None:
        """Create a ground shockwave."""
        self._shockwave_active = True
        self._shockwave_timer_active = self._shockwave_duration
        self.trigger_screen_shake(3.0, 0.3)
        
        logger.debug(f"Boss2: Shockwave!")
        self._event_system.emit(
            "REQUEST_HAZARD",
            hazard_type="shockwave",
            x=self.x + self.width / 2,
            y=680,  # Ground level
            speed=5.0,
            damage=1,
            width=60,
        )
    
    def _scream_attack(self) -> None:
        """Faces scream, causing screen distortion."""
        intensity = self.current_phase * 0.3
        logger.debug(f"Boss2: Scream attack! Intensity={intensity}")
        self._event_system.emit(
            "REQUEST_SCREEN_GLITCH",
            intensity=intensity,
            duration=0.5,
        )
        self._event_system.emit(
            "REQUEST_HORROR_AUDIO",
            audio_type="scream_chorus",
            volume=0.6,
        )
    
    def take_damage(self, damage: int, hit_x: float, hit_y: float) -> bool:
        """
        Take damage. Heart weak point = 2x damage.
        Body shots = half damage.
        """
        if not self.is_alive:
            return False
        
        actual_damage = damage
        
        if self.is_hit_on_weak_point(hit_x, hit_y):
            actual_damage = int(damage * 2.0)
            logger.info(f"Boss2: HEART HIT! {actual_damage} damage")
        elif self._heart_exposed:
            # Hit body while heart exposed = normal damage
            pass
        else:
            # Body shot = half damage
            actual_damage = max(1, damage // 2)
        
        self.hp = max(0, self.hp - actual_damage)
        
        logger.debug(f"Boss2 HP: {self.hp}/{self.max_hp}")
        
        self._event_system.emit(
            "BOSS_DAMAGED",
            boss_name=self.boss_name,
            damage=actual_damage,
            hp=self.hp,
            max_hp=self.max_hp,
            hit_weak_point=self.is_hit_on_weak_point(hit_x, hit_y)
        )
        
        # Hit reaction: faces bleed more
        self.trigger_screen_shake(1.0, 0.1)
        
        if self.hp <= 0:
            self.die()
            return True
        
        self.check_phase_transition()
        return True
    
    def get_hitbox(self) -> Tuple[float, float, float, float]:
        """Get boss hitbox with body bob."""
        return (
            self.x,
            self.y + self._body_bob,
            self.width,
            self.height
        )