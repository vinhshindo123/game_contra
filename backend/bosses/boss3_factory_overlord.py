"""
Boss 3: Flesh Mass for CONTRA: HỒNG THỦY KÝ SINH.
Stage 3 boss - Giant blob of fused corpses that spawns parasite bugs.
"""

import logging
import random
import math
from typing import Optional, Tuple, List

from backend.bosses.boss_base import BossBase
from backend.bosses.boss_data import BossDatabase, BossData
from backend.core.event_system import GameEvent

logger = logging.getLogger(__name__)


class Boss3FleshMass(BossBase):
    """
    Stage 3 Boss: Khối Thịt Ký Sinh (Flesh Mass)
    
    Phase 1 (100%-40% HP):
    - Massive undulating blob of fused soldier corpses
    - Multiple arms reach out from the mass
    - Tentacles whip at player from random angles
    - Spawns parasite bugs periodically
    - Weak point: Glowing tumor in center (exposed 3s every 6s)
    
    Phase 2 (40%-0% HP):
    - Mass becomes more aggressive
    - CONSTANTLY spawns parasite bugs (must shake off!)
    - Tentacles attack faster and in pairs
    - Floor becomes sticky (slows player)
    - Flesh chunks fall from ceiling
    - Weak point: Exposed heart (smaller, faster movement)
    
    Jump-scare Phase 1: Screen goes black 3s, female voice whispers,
    then all trees turn into bone pillars
    
    SPECIAL MECHANIC: Player must use SHAKE gesture to remove 
    parasite bugs while fighting the boss!
    """
    
    def __init__(self, x: float = 500, y: float = 200) -> None:
        data: BossData = BossDatabase.get_boss_data(3)
        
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
        
        # Undulating animation
        self._undulate_timer: float = 0.0
        self._undulate_frequency: float = 1.5
        self._undulate_amplitude: float = 8.0
        self._undulate_scale_x: float = 1.0
        self._undulate_scale_y: float = 1.0
        
        # Tentacle attacks
        self._tentacle_timer: float = 2.0
        self._tentacle_interval: float = 2.0
        self._tentacle_count: int = 1  # Number of simultaneous tentacles
        self._active_tentacles: List[dict] = []
        
        # Parasite bug spawning
        self._bug_spawn_timer: float = 4.0
        self._bug_spawn_interval: float = 4.0
        self._bugs_spawned: int = 0
        self._max_bugs_on_screen: int = 5
        
        # Flesh chunks (phase 2)
        self._chunk_timer: float = 3.0
        self._chunk_interval: float = 3.0
        
        # Sticky floor (phase 2)
        self._floor_sticky: bool = False
        
        # Face screaming
        self._scream_timer: float = 8.0
        self._scream_interval: float = 8.0
        self._facing_player: bool = False
        
        logger.info(f"Boss3 '{self.boss_name}' initialized at ({x}, {y})")
    
    def update(self, delta_time: float, player: Optional[object] = None) -> None:
        """Update flesh mass behavior."""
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
        self._update_undulation(delta_time)
        self._update_active_tentacles(delta_time)
        
        # Track player for facing
        if self._player_ref:
            px, _ = self._player_ref.get_position()
            self._facing_player = px > self.x
        
        # Phase-specific behavior
        if self.current_phase == 1:
            self._update_phase1(delta_time)
        elif self.current_phase == 2:
            self._update_phase2(delta_time)
        
        # Scream periodically
        self._scream_timer -= delta_time
        if self._scream_timer <= 0:
            self._scream_timer = self._scream_interval
            self._scream_attack()
        
        # Expose weak point
        if not self._weak_point_on_cooldown and not self.weak_point_active:
            self.expose_weak_point(3.0)
            center_x = self.x + self.width / 2
            center_y = self.y + self.height / 2
            self.weak_point_x = center_x - self.weak_point_width / 2
            self.weak_point_y = center_y - self.weak_point_height / 2
        
        # Update animation
        self.update_animation(delta_time)
    
    def _update_undulation(self, delta_time: float) -> None:
        """Animate the flesh undulating."""
        self._undulate_timer += delta_time
        undulate = math.sin(self._undulate_timer * self._undulate_frequency * math.pi * 2)
        
        self._undulate_scale_x = 1.0 + undulate * 0.05
        self._undulate_scale_y = 1.0 + undulate * 0.08
        
        if self.current_phase == 2:
            # Faster, more intense undulation
            self._undulate_scale_x = 1.0 + undulate * 0.1
            self._undulate_scale_y = 1.0 + undulate * 0.15
    
    def _update_active_tentacles(self, delta_time: float) -> None:
        """Update active tentacle attacks."""
        for tentacle in self._active_tentacles[:]:
            tentacle['lifetime'] -= delta_time
            if tentacle['lifetime'] <= 0:
                self._active_tentacles.remove(tentacle)
    
    def _update_phase1(self, delta_time: float) -> None:
        """Phase 1: Tentacle attacks and bug spawning."""
        # Tentacle attacks
        self._tentacle_timer -= delta_time
        if self._tentacle_timer <= 0:
            self._tentacle_timer = self._tentacle_interval
            for _ in range(self._tentacle_count):
                self._spawn_tentacle()
        
        # Spawn parasite bugs
        self._bug_spawn_timer -= delta_time
        if self._bug_spawn_timer <= 0 and self._bugs_spawned < self._max_bugs_on_screen:
            self._bug_spawn_timer = self._bug_spawn_interval
            self._spawn_parasite_bug()
    
    def _update_phase2(self, delta_time: float) -> None:
        """Phase 2: More aggressive, constant bugs, sticky floor."""
        # Activate sticky floor
        if not self._floor_sticky:
            self._floor_sticky = True
            self._event_system.emit("REQUEST_FLOOR_EFFECT", effect_type="sticky", slow_amount=0.5)
            logger.warning("Boss3: Floor became sticky!")
        
        # More tentacles
        self._tentacle_timer -= delta_time
        if self._tentacle_timer <= 0:
            self._tentacle_timer = self._tentacle_interval * 0.6
            for _ in range(self._tentacle_count + 1):  # Extra tentacle
                self._spawn_tentacle()
        
        # CONSTANT bug spawning
        self._bug_spawn_timer -= delta_time
        if self._bug_spawn_timer <= 0 and self._bugs_spawned < self._max_bugs_on_screen * 2:
            self._bug_spawn_timer = self._bug_spawn_interval * 0.5
            self._spawn_parasite_bug()
        
        # Flesh chunks from ceiling
        self._chunk_timer -= delta_time
        if self._chunk_timer <= 0:
            self._chunk_timer = self._chunk_interval
            self._drop_flesh_chunk()
    
    def _spawn_tentacle(self) -> None:
        """Spawn a tentacle attack."""
        if not self._player_ref:
            target_x = random.uniform(100, 1100)
            target_y = random.uniform(300, 650)
        else:
            target_x = self._player_ref.get_position()[0]
            target_y = self._player_ref.get_position()[1]
        
        # Tentacle comes from a random point on the flesh mass
        source_x = self.x + random.uniform(50, self.width - 50)
        source_y = self.y + random.uniform(30, self.height - 30)
        
        tentacle_data = {
            'source_x': source_x,
            'source_y': source_y,
            'target_x': target_x,
            'target_y': target_y,
            'lifetime': 1.5,
            'damage': 1,
        }
        self._active_tentacles.append(tentacle_data)
        
        logger.debug(f"Boss3: Tentacle from ({source_x:.0f},{source_y:.0f}) to ({target_x:.0f},{target_y:.0f})")
        self._event_system.emit(
            "REQUEST_TENTACLE_ATTACK",
            **tentacle_data
        )
    
    def _spawn_parasite_bug(self) -> None:
        """Spawn a parasite bug that flies toward player."""
        self._bugs_spawned += 1
        
        spawn_x = self.x + random.uniform(30, self.width - 30)
        spawn_y = self.y + random.uniform(20, self.height - 20)
        
        logger.debug(f"Boss3: Spawning parasite bug #{self._bugs_spawned} at ({spawn_x:.0f}, {spawn_y:.0f})")
        self._event_system.emit(
            GameEvent.REQUEST_ENEMY_SPAWN,
            enemy_type="PARASITE_BUG",
            x=spawn_x,
            y=spawn_y,
            target_x=self._player_ref.get_position()[0] if self._player_ref else 640,
            target_y=self._player_ref.get_position()[1] if self._player_ref else 400,
        )
    
    def _drop_flesh_chunk(self) -> None:
        """Drop a flesh chunk from ceiling (phase 2)."""
        chunk_x = random.uniform(100, 1100)
        logger.debug(f"Boss3: Flesh chunk falling at x={chunk_x:.0f}")
        self._event_system.emit(
            "REQUEST_HAZARD",
            hazard_type="falling_flesh",
            x=chunk_x,
            y=-50,
            speed=4.0,
            damage=2,
            explosion_radius=30,
        )
    
    def _scream_attack(self) -> None:
        """All faces scream in unison."""
        intensity = 0.5 if self.current_phase == 1 else 0.8
        logger.debug(f"Boss3: Chorus scream! Intensity={intensity}")
        self._event_system.emit(
            "REQUEST_SCREEN_GLITCH",
            intensity=intensity,
            duration=0.8,
        )
        self._event_system.emit(
            "REQUEST_HORROR_AUDIO",
            audio_type="flesh_scream",
            volume=0.7,
        )
    
    def on_parasite_bug_killed(self) -> None:
        """Called when a spawned parasite bug is killed."""
        self._bugs_spawned = max(0, self._bugs_spawned - 1)
    
    def take_damage(self, damage: int, hit_x: float, hit_y: float) -> bool:
        """
        Take damage. Tumor weak point = 2x damage.
        Body hits do reduced damage but cause bugs to spawn.
        """
        if not self.is_alive:
            return False
        
        actual_damage = damage
        
        if self.is_hit_on_weak_point(hit_x, hit_y):
            actual_damage = int(damage * 2.0)
            logger.info(f"Boss3: TUMOR HIT! {actual_damage} damage")
        else:
            # Body hit: less damage but may spawn bug
            actual_damage = max(1, damage // 2)
            if random.random() < 0.3:  # 30% chance to spawn bug on body hit
                self._spawn_parasite_bug()
        
        self.hp = max(0, self.hp - actual_damage)
        
        logger.debug(f"Boss3 HP: {self.hp}/{self.max_hp}")
        
        self._event_system.emit(
            "BOSS_DAMAGED",
            boss_name=self.boss_name,
            damage=actual_damage,
            hp=self.hp,
            max_hp=self.max_hp,
            hit_weak_point=self.is_hit_on_weak_point(hit_x, hit_y)
        )
        
        # Reaction: mass quivers
        self._undulate_amplitude = 12.0
        
        if self.hp <= 0:
            self.die()
            return True
        
        self.check_phase_transition()
        return True
    
    def get_hitbox(self) -> Tuple[float, float, float, float]:
        """Get boss hitbox with undulation scaling."""
        scaled_w = self.width * self._undulate_scale_x
        scaled_h = self.height * self._undulate_scale_y
        offset_x = (self.width - scaled_w) / 2
        offset_y = (self.height - scaled_h) / 2
        return (
            self.x + offset_x,
            self.y + offset_y,
            scaled_w,
            scaled_h
        )