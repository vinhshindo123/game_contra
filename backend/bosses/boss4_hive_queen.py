"""
Boss 4: Twin Crushers for CONTRA: HỒNG THỦY KÝ SINH.
Stage 4 boss - Two giant mechanical blood-stained arms that crush from both sides.
"""

import logging
import random
import math
from typing import Optional, Tuple

from backend.bosses.boss_base import BossBase
from backend.bosses.boss_data import BossDatabase, BossData

logger = logging.getLogger(__name__)


class Boss4TwinCrushers(BossBase):
    """
    Stage 4 Boss: Tay Đập Đôi (Twin Crushers)
    
    Two giant mechanical arms with human hands, blood-stained,
    coming from left and right sides of the screen.
    
    Phase 1 (100%-50% HP):
    - Left and right arms alternate slamming down
    - Shockwaves on each slam
    - Arms sweep horizontally occasionally
    - Conveyor belts push player toward center
    - Weak point: Chest cavity (opens 2s after each slam)
    
    Phase 2 (50%-0% HP):
    - Both arms slam SIMULTANEOUSLY (harder to dodge)
    - Faster slam frequency
    - Arms grab and throw debris
    - Sparks and blood spray on each slam
    - Crushing machines activate on sides (instant kill zones)
    - Weak point: Exposed heart (smaller, only 1.5s window)
    
    Jump-scare before boss room: Corpse falls from ceiling,
    then gets crushed by machine in front of player
    
    HP is shared between both arms (120 total, 60 each conceptually)
    """
    
    def __init__(self) -> None:
        data: BossData = BossDatabase.get_boss_data(4)
        
        super().__init__()
        # Boss is positioned in center, arms come from sides
        self.x = 440  # Center of screen
        self.y = 100
        self.width = 400  # Space between arms
        self.height = 500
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
        
        # Left arm
        self._left_arm_x: float = 0.0
        self._left_arm_y: float = 100.0
        self._left_arm_state: str = "raised"  # raised, slamming, resting, sweeping
        self._left_arm_timer: float = 0.0
        self._left_arm_width: int = 200
        self._left_arm_height: int = 500
        
        # Right arm
        self._right_arm_x: float = 1080.0
        self._right_arm_y: float = 100.0
        self._right_arm_state: str = "raised"
        self._right_arm_timer: float = 0.0
        self._right_arm_width: int = 200
        self._right_arm_height: int = 500
        
        # Slam timings
        self._slam_interval: float = 3.0
        self._slam_timer: float = 1.5  # Offset so arms alternate
        self._slam_duration: float = 0.8
        self._rest_duration: float = 1.0
        
        # Weak point (chest/heart)
        self._chest_open: bool = False
        self._chest_timer: float = 0.0
        self._chest_duration: float = 2.0
        self._chest_cooldown: float = 3.0
        self._chest_cooldown_active: bool = False
        
        # Sweep attack
        self._sweep_timer: float = 8.0
        self._sweep_interval: float = 8.0
        self._sweep_duration: float = 1.5
        self._sweep_active: bool = False
        self._sweep_arm: str = "left"  # Which arm is sweeping
        
        # Debris (phase 2)
        self._debris_timer: float = 4.0
        self._debris_interval: float = 4.0
        
        # Crusher walls (phase 2)
        self._crushers_active: bool = False
        self._crusher_left_x: float = 100.0
        self._crusher_right_x: float = 1180.0
        self._crusher_speed: float = 20.0  # Pixels per second
        
        logger.info(f"Boss4 '{self.boss_name}' initialized")
    
    def update(self, delta_time: float, player: Optional[object] = None) -> None:
        """Update twin crushers behavior."""
        if not self.is_alive:
            self._death_animation_timer -= delta_time
            # Arms fall apart
            self._left_arm_y += 200 * delta_time
            self._right_arm_y += 200 * delta_time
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
        self._update_arm_states(delta_time)
        self._update_chest(delta_time)
        
        # Sweep attack
        self._sweep_timer -= delta_time
        if self._sweep_timer <= 0 and not self._sweep_active:
            self._start_sweep()
        
        if self._sweep_active:
            self._update_sweep(delta_time)
        
        # Phase 2
        if self.current_phase == 2:
            self._update_phase2(delta_time)
        
        # Update animation
        self.update_animation(delta_time)
    
    def _update_arm_states(self, delta_time: float) -> None:
        """Update both arms' slam cycles."""
        slam_interval = self._slam_interval
        if self.current_phase == 2:
            slam_interval = self._slam_interval * 0.6
            # Both arms slam together
            self._update_single_arm(delta_time, 'left', slam_interval, 0)
            self._update_single_arm(delta_time, 'right', slam_interval, 0)
        else:
            # Alternating slams
            self._update_single_arm(delta_time, 'left', slam_interval, 0)
            self._update_single_arm(delta_time, 'right', slam_interval, slam_interval / 2)
    
    def _update_single_arm(
        self, delta_time: float, arm: str, interval: float, offset: float
    ) -> None:
        """Update a single arm's state machine."""
        timer_attr = f"_{arm}_arm_timer"
        state_attr = f"_{arm}_arm_state"
        
        current_timer = getattr(self, timer_attr)
        current_timer -= delta_time
        
        if current_timer <= 0:
            current_state = getattr(self, state_attr)
            
            if current_state == "raised":
                # Start slamming
                setattr(self, state_attr, "slamming")
                current_timer = self._slam_duration
                logger.debug(f"Boss4: {arm} arm SLAMMING!")
            elif current_state == "slamming":
                # Slam impact!
                self._on_slam_impact(arm)
                setattr(self, state_attr, "resting")
                current_timer = self._rest_duration
            elif current_state == "resting":
                # Raise back up
                setattr(self, state_attr, "raised")
                current_timer = interval
                # Open chest after a slam
                if not self._chest_open and not self._chest_cooldown_active:
                    self._open_chest()
        
        setattr(self, timer_attr, current_timer)
    
    def _on_slam_impact(self, arm: str) -> None:
        """Handle arm slam impact effects."""
        impact_x = 200 if arm == 'left' else 1080
        
        logger.debug(f"Boss4: {arm} arm IMPACT at x={impact_x}!")
        
        # Shockwave
        self._event_system.emit(
            "REQUEST_HAZARD",
            hazard_type="shockwave",
            x=impact_x,
            y=680,
            speed=6.0,
            damage=2,
            width=80,
        )
        
        # Screen shake
        self.trigger_screen_shake(4.0, 0.3)
        
        # Blood spray (phase 2)
        if self.current_phase == 2:
            self._event_system.emit(
                "REQUEST_BLOOD_SPRAY",
                x=impact_x,
                y=500,
                amount=30,
            )
    
    def _open_chest(self) -> None:
        """Open the chest cavity, exposing the weak point."""
        self._chest_open = True
        self._chest_timer = self._chest_duration if self.current_phase == 1 else 1.5
        
        # Position weak point in center
        self.expose_weak_point(self._chest_timer)
        center_x = 640  # Middle of screen
        center_y = 350
        self.weak_point_x = center_x - self.weak_point_width / 2
        self.weak_point_y = center_y - self.weak_point_height / 2
        
        logger.debug(f"Boss4: Chest opened! Weak point at ({self.weak_point_x:.0f}, {self.weak_point_y:.0f})")
    
    def _update_chest(self, delta_time: float) -> None:
        """Update chest open/close state."""
        if self._chest_open:
            self._chest_timer -= delta_time
            if self._chest_timer <= 0:
                self._chest_open = False
                self._chest_cooldown_active = True
                self._chest_cooldown = self._chest_duration
                logger.debug("Boss4: Chest closed")
        
        if self._chest_cooldown_active:
            self._chest_cooldown -= delta_time
            if self._chest_cooldown <= 0:
                self._chest_cooldown_active = False
    
    def _start_sweep(self) -> None:
        """Start a horizontal sweep attack."""
        self._sweep_active = True
        self._sweep_timer = self._sweep_duration
        self._sweep_arm = random.choice(['left', 'right'])
        
        logger.debug(f"Boss4: {self._sweep_arm} arm SWEEPING!")
    
    def _update_sweep(self, delta_time: float) -> None:
        """Update sweep attack."""
        self._sweep_timer -= delta_time
        
        if self._sweep_arm == 'left':
            # Left arm sweeps rightward
            self._left_arm_x += 300 * delta_time
            # Damage player if touched
            if self._player_ref:
                px, py = self._player_ref.get_position()
                if (self._left_arm_x < px < self._left_arm_x + self._left_arm_width and
                    self._left_arm_y < py < self._left_arm_y + self._left_arm_height):
                    self._player_ref.take_damage("boss_sweep") if hasattr(self._player_ref, 'take_damage') else None
        else:
            # Right arm sweeps leftward
            self._right_arm_x -= 300 * delta_time
            if self._player_ref:
                px, py = self._player_ref.get_position()
                if (self._right_arm_x < px < self._right_arm_x + self._right_arm_width and
                    self._right_arm_y < py < self._right_arm_y + self._right_arm_height):
                    self._player_ref.take_damage("boss_sweep") if hasattr(self._player_ref, 'take_damage') else None
        
        if self._sweep_timer <= 0:
            # Return arm to original position
            self._sweep_active = False
            self._left_arm_x = 0.0
            self._right_arm_x = 1080.0
            self._sweep_timer = self._sweep_interval
            logger.debug("Boss4: Sweep ended")
    
    def _update_phase2(self, delta_time: float) -> None:
        """Phase 2: Crusher walls and debris."""
        # Activate crusher walls
        if not self._crushers_active:
            self._crushers_active = True
            logger.warning("Boss4: CRUSHER WALLS ACTIVATED!")
        
        # Move crusher walls inward
        self._crusher_left_x += self._crusher_speed * delta_time
        self._crusher_right_x -= self._crusher_speed * delta_time
        
        # Instant kill if player touches crusher walls
        if self._player_ref:
            px, _ = self._player_ref.get_position()
            if px < self._crusher_left_x + 20 or px > self._crusher_right_x - 20:
                self._player_ref.take_damage("crusher_wall") if hasattr(self._player_ref, 'take_damage') else None
                logger.critical("Boss4: Player crushed by wall!")
        
        # Debris
        self._debris_timer -= delta_time
        if self._debris_timer <= 0:
            self._debris_timer = self._debris_interval
            self._throw_debris()
    
    def _throw_debris(self) -> None:
        """Throw debris from arms toward player."""
        source_x = 200 if random.random() < 0.5 else 1080
        
        logger.debug(f"Boss4: Throwing debris from x={source_x}")
        self._event_system.emit(
            "REQUEST_HAZARD",
            hazard_type="debris",
            x=source_x,
            y=random.uniform(200, 500),
            target_x=self._player_ref.get_position()[0] if self._player_ref else 640,
            target_y=self._player_ref.get_position()[1] if self._player_ref else 400,
            speed=5.0,
            damage=2,
        )
    
    def take_damage(self, damage: int, hit_x: float, hit_y: float) -> bool:
        """
        Take damage. Chest/heart weak point = 2x damage.
        Arms take no damage (only chest is vulnerable).
        """
        if not self.is_alive:
            return False
        
        # Only weak point takes damage
        if not self.is_hit_on_weak_point(hit_x, hit_y):
            # Sparks but no damage
            self._event_system.emit(
                "BOSS_DAMAGED",
                boss_name=self.boss_name,
                damage=0,
                hp=self.hp,
                max_hp=self.max_hp,
                hit_weak_point=False
            )
            return False
        
        actual_damage = int(damage * self.get_damage_multiplier())
        self.hp = max(0, self.hp - actual_damage)
        
        logger.info(f"Boss4: CHEST HIT! {actual_damage} damage. HP: {self.hp}/{self.max_hp}")
        
        self._event_system.emit(
            "BOSS_DAMAGED",
            boss_name=self.boss_name,
            damage=actual_damage,
            hp=self.hp,
            max_hp=self.max_hp,
            hit_weak_point=True
        )
        
        self.trigger_screen_shake(2.0, 0.2)
        
        if self.hp <= 0:
            self.die()
            return True
        
        self.check_phase_transition()
        return True
    
    def get_hitbox(self) -> Tuple[float, float, float, float]:
        """Boss hitbox is the vulnerable area between arms."""
        return (
            self._left_arm_x + self._left_arm_width,
            self.y,
            self._right_arm_x - (self._left_arm_x + self._left_arm_width),
            self.height
        )
    
    def get_arm_hitboxes(self) -> dict:
        """Get hitboxes for both arms."""
        return {
            'left': (
                self._left_arm_x, self._left_arm_y,
                self._left_arm_width, self._left_arm_height
            ),
            'right': (
                self._right_arm_x, self._right_arm_y,
                self._right_arm_width, self._right_arm_height
            ),
        }
    
    def get_crusher_walls(self) -> Tuple[float, float]:
        """Get current crusher wall positions."""
        return (self._crusher_left_x, self._crusher_right_x)