"""
Boss 5: Hive Heart for CONTRA: HỒNG THỦY KÝ SINH.
Final boss - The heart of Red Talon with gesture-copying ability.
"""

import logging
import random
from typing import Optional, Tuple

from backend.bosses.boss_base import BossBase
from backend.bosses.boss_data import BossDatabase, BossData
from backend.core.event_system import GameEvent
logger = logging.getLogger(__name__)


class Boss5HiveHeart(BossBase):
    """
    Stage 5 Final Boss: Tim Tổ Ong (Hive Heart)
    
    Phase 1 (100%-66% HP):
    - Giant beating heart in center of screen
    - Pumps blood waves across the floor
    - Summons elite soldiers
    - Weak point: The eye (opens periodically)
    
    Phase 2 (66%-33% HP):
    - Spawns shadow clones of the player
    - Clones mimic player's weapon
    - Heart beats faster, blood waves more frequent
    
    Phase 3 (33%-0% HP):
    - FAKE DEATH: Screen goes black, heart appears to die
    - GIANT EYE opens and WATCHES the player through webcam
    - Eye COPIES the player's gestures with delay
    - If player moves, eye attacks with copied gesture
    - If player stays still for 5 seconds, eye closes
    - Weak point only exposed during eye's copying moment
    
    JUMPSCARE: At 10% HP, shows player's distorted face from webcam
    """
    
    def __init__(self, x: float = 512, y: float = 200) -> None:
        data: BossData = BossDatabase.get_boss_data(5)
        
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
        
        # Heart beat
        self._beat_timer: float = 0.0
        self._beat_interval: float = 1.5  # Seconds between beats
        self._beat_scale: float = 1.0
        self._beat_amplitude: float = 0.1
        
        # Blood wave
        self._blood_wave_timer: float = 3.0
        self._blood_wave_interval: float = 3.0
        
        # Summon
        self._summon_timer: float = 5.0
        self._summon_interval: float = 5.0
        
        # Clone
        self._clone_timer: float = 4.0
        self._clone_interval: float = 4.0
        self._active_clones: int = 0
        self._max_clones: int = 3
        
        # Phase 3: Eye mechanics
        self._eye_open: bool = False
        self._eye_timer: float = 0.0
        self._eye_duration: float = 5.0
        self._fake_death_active: bool = False
        self._fake_death_timer: float = 3.0
        self._gesture_copy_timer: float = 0.0
        self._gesture_copy_delay: float = 0.5  # Delay before copying
        self._player_moved_during_eye: bool = False
        
        logger.info(f"Boss5 '{self.boss_name}' initialized ")
    
    def update(self, delta_time: float, player: Optional[object] = None) -> None:
        """Update final boss behavior."""
        if not self.is_alive:
            self._death_animation_timer -= delta_time
            self.update_animation(delta_time)
            if self._death_animation_timer <= 0:
                self.is_active = False
            return
        
        self._player_ref = player
        
        # Intro sequence
        if not self._intro_complete:
            self._intro_timer -= delta_time
            if self._intro_timer <= 0:
                self._intro_complete = True
                self._event_system.emit("BOSS_INTRO_COMPLETE", boss_name=self.boss_name)
            return
        
        # Update weak point
        self.update_weak_point(delta_time)
        
        # Heart beat animation
        self._update_heart_beat(delta_time)
        
        # Phase-specific behavior
        if self.current_phase == 1:
            self._update_phase1(delta_time)
        elif self.current_phase == 2:
            self._update_phase2(delta_time)
        elif self.current_phase == 3:
            self._update_phase3(delta_time)
        
        # Update animation
        self.update_animation(delta_time)
    
    def _update_heart_beat(self, delta_time: float) -> None:
        """Animate heart beating."""
        import math
        self._beat_timer += delta_time
        beat_progress = (self._beat_timer % self._beat_interval) / self._beat_interval
        self._beat_scale = 1.0 + math.sin(beat_progress * math.pi * 2) * self._beat_amplitude
        
        # Faster beating in later phases
        if self.current_phase == 2:
            self._beat_interval = 1.0
            self._beat_amplitude = 0.15
        elif self.current_phase == 3:
            self._beat_interval = 0.7
            self._beat_amplitude = 0.2
    
    def _update_phase1(self, delta_time: float) -> None:
        """Phase 1: Blood waves and summons."""
        # Blood waves
        self._blood_wave_timer -= delta_time
        if self._blood_wave_timer <= 0:
            self._blood_wave_timer = self._blood_wave_interval
            self._spawn_blood_wave()
        
        # Summon elite soldiers
        self._summon_timer -= delta_time
        if self._summon_timer <= 0:
            self._summon_timer = self._summon_interval
            self._summon_elite()
        
        # Eye opens periodically
        if not self._weak_point_on_cooldown and not self.weak_point_active:
            self.expose_weak_point(2.5)
            self.weak_point_x = self.x + self.width / 2 - self.weak_point_width / 2
            self.weak_point_y = self.y + self.height / 2 - self.weak_point_height / 2
    
    def _update_phase2(self, delta_time: float) -> None:
        """Phase 2: Player clones."""
        # Blood waves (faster)
        self._blood_wave_timer -= delta_time
        if self._blood_wave_timer <= 0:
            self._blood_wave_timer = self._blood_wave_interval * 0.7
            self._spawn_blood_wave()
        
        # Spawn shadow clones
        self._clone_timer -= delta_time
        if self._clone_timer <= 0 and self._active_clones < self._max_clones:
            self._clone_timer = self._clone_interval
            self._spawn_clone()
        
        # Eye opens less often
        if not self._weak_point_on_cooldown and not self.weak_point_active:
            if random.random() < 0.5:
                self.expose_weak_point(2.0)
                self.weak_point_x = self.x + self.width / 2 - self.weak_point_width / 2
                self.weak_point_y = self.y + self.height / 2 - self.weak_point_height / 2
    
    def _update_phase3(self, delta_time: float) -> None:
        """Phase 3: Fake death and eye mechanic."""
        if not self._fake_death_active:
            # Fake death: screen goes dark
            self._fake_death_active = True
            self._fake_death_timer = 3.0
            logger.critical("Boss5: FAKE DEATH - Screen going dark!")
            self._event_system.emit("SCREEN_FADE_OUT", duration=1.0)
            return
        
        # Countdown fake death
        if self._fake_death_timer > 0:
            self._fake_death_timer -= delta_time
            if self._fake_death_timer <= 0:
                # Eye opens!
                self._eye_open = True
                self._eye_timer = self._eye_duration
                self._player_moved_during_eye = False
                self._gesture_copy_timer = 0.0
                
                logger.critical("Boss5: GIANT EYE OPENED! Watching player...")
                self._event_system.emit(
                    "BOSS_EYE_OPENED",
                    boss_name=self.boss_name,
                    message="ĐỪNG CỬ ĐỘNG!"
                )
            return
        
        # Eye mechanic
        if self._eye_open:
            self._eye_timer -= delta_time
            
            # Detect player movement (from gesture system)
            if self._player_ref:
                # This would be connected to gesture detection
                # For now, use random to simulate
                player_did_move = random.random() < 0.1  # 10% chance per frame
                if player_did_move:
                    self._player_moved_during_eye = True
                    self._gesture_copy_timer = self._gesture_copy_delay
                    
                    logger.warning("Boss5: Player moved! Eye copies gesture!")
                    self._event_system.emit(
                        "BOSS_EYE_COPYING",
                        boss_name=self.boss_name,
                        message="NÓ ĐÃ THẤY BẠN CỬ ĐỘNG!"
                    )
                    
                    # Eye attacks with copied gesture
                    self._eye_attack()
            
            # If player survives 5 seconds without moving
            if self._eye_timer <= 0 and not self._player_moved_during_eye:
                self._eye_open = False
                logger.info("Boss5: Player survived the eye! Eye closing...")
                self._event_system.emit(
                    "BOSS_EYE_CLOSED",
                    boss_name=self.boss_name,
                    message="Mắt đã nhắm lại..."
                )
            
            # Expose weak point briefly after eye attack
            if self._player_moved_during_eye and not self.weak_point_active:
                self.expose_weak_point(1.5)
                self.weak_point_x = self.x + self.width / 2 - self.weak_point_width / 2
                self.weak_point_y = self.y + self.height / 2 - self.weak_point_height / 2
    
    def _spawn_blood_wave(self) -> None:
        """Spawn blood wave across the floor."""
        logger.debug("Boss5: Blood wave!")
        self._event_system.emit(
            "REQUEST_HAZARD",
            hazard_type="blood_wave",
            y=650,  # Floor level
            speed=4.0,
            damage=1,
        )
    
    def _summon_elite(self) -> None:
        """Summon elite Red Talon soldiers."""
        spawn_x = random.choice([100, 1100])
        logger.debug(f"Boss5: Summoning elite soldier at x={spawn_x}")
        self._event_system.emit(
            GameEvent.REQUEST_ENEMY_SPAWN,
            enemy_type="SOLDIER",
            x=spawn_x,
            y=0,
        )
    
    def _spawn_clone(self) -> None:
        """Spawn a shadow clone of the player."""
        if not self._player_ref:
            return
        
        self._active_clones += 1
        px, py = self._player_ref.get_position()
        
        logger.warning(f"Boss5: Spawning player clone! Active clones: {self._active_clones}")
        self._event_system.emit(
            "REQUEST_CLONE_SPAWN",
            x=px + random.uniform(-100, 100),
            y=py,
            weapon=self._player_ref.get_current_weapon().name if self._player_ref else "MACHINE_GUN",
        )
    
    def _eye_attack(self) -> None:
        """Eye attacks the player with copied gesture."""
        logger.critical("Boss5: EYE ATTACK!")
        self._event_system.emit(
            "REQUEST_EYE_ATTACK",
            boss_name=self.boss_name,
            damage=3,
            attack_type="psychic_blast",
        )
        self.trigger_screen_shake(10.0, 0.5)
    
    def take_damage(self, damage: int, hit_x: float, hit_y: float) -> bool:
        """
        Take damage. Only takes damage on weak point (the eye).
        Body shots do no damage.
        
        Args:
            damage: Damage amount
            hit_x, hit_y: Hit position
            
        Returns:
            True if damage was dealt
        """
        if not self.is_alive:
            return False
        
        # Only weak point takes damage
        if not self.is_hit_on_weak_point(hit_x, hit_y):
            # Sparks effect but no damage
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
        
        logger.info(
            f"Boss5: Eye hit! {actual_damage} damage. "
            f"HP: {self.hp}/{self.max_hp}"
        )
        
        self._event_system.emit(
            "BOSS_DAMAGED",
            boss_name=self.boss_name,
            damage=actual_damage,
            hp=self.hp,
            max_hp=self.max_hp,
            hit_weak_point=True
        )
        
        # Screen shake on hit
        self.trigger_screen_shake(3.0, 0.2)
        
        if self.hp <= 0:
            self.die()
            return True
        
        # Check phase transition
        self.check_phase_transition()
        
        return True
    
    def get_hitbox(self) -> Tuple[float, float, float, float]:
        """Get boss hitbox (the heart)."""
        scale = self._beat_scale
        scaled_width = int(self.width * scale)
        scaled_height = int(self.height * scale)
        offset_x = (self.width - scaled_width) // 2
        offset_y = (self.height - scaled_height) // 2
        return (
            self.x + offset_x,
            self.y + offset_y,
            scaled_width,
            scaled_height
        )