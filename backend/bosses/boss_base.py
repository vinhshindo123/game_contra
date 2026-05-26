"""
Abstract Base Class for all Bosses in CONTRA: HỒNG THỦY KÝ SINH.
Defines multi-phase boss fight system with weak points and cinematic events.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import logging

from backend.config import BossPhase
from backend.core.event_system import EventSystem, GameEvent

logger = logging.getLogger(__name__)


@dataclass
class BossBase(ABC):
    """
    Abstract base class for all boss fights.
    
    Features:
    - Multi-phase battles (2-3 phases)
    - Weak point system
    - Phase transition events
    - Boss intro/outro animations
    - Jump-scare triggers
    - Screen shake effects
    - Boss health bar support
    
    Attributes:
        x, y: Position
        width, height: Sprite dimensions
        hp, max_hp: Health
        current_phase: Current boss phase
        total_phases: Number of phases
        boss_name: Display name
        stage_id: Which stage this boss belongs to
        is_alive: Whether boss is active
        is_active: Whether boss is in play
        weak_point_active: Whether weak point can be hit
        weak_point_x, weak_point_y: Weak point position
        weak_point_width, weak_point_height: Weak point hitbox
        score_value: Points awarded on defeat
        animation_name: Current animation
        animation_frame: Current frame
        animation_timer: Frame timer
        total_animation_frames: Frames in animation
        animation_fps: Animation speed
        phase_thresholds: HP percentages for phase transitions
        jump_scare_triggered: Whether jump-scare has played
    """
    
    # Position & Size
    x: float = 0.0
    y: float = 0.0
    width: int = 256
    height: int = 128
    
    # Stats
    hp: int = 50
    max_hp: int = 50
    current_phase: int = 1
    total_phases: int = 2
    boss_name: str = "Unknown Boss"
    stage_id: int = 1
    is_alive: bool = True
    is_active: bool = True
    score_value: int = 1000
    
    # Weak point
    weak_point_active: bool = False
    weak_point_x: float = 0.0
    weak_point_y: float = 0.0
    weak_point_width: int = 40
    weak_point_height: int = 40
    _weak_point_timer: float = 0.0
    _weak_point_duration: float = 2.0
    _weak_point_cooldown: float = 4.0
    _weak_point_on_cooldown: bool = False
    
    # Animation
    animation_name: str = "idle"
    animation_frame: int = 0
    animation_timer: float = 0.0
    total_animation_frames: int = 3
    animation_fps: float = 4.0
    
    # Phase thresholds (HP percentages, 0.0-1.0)
    phase_thresholds: List[float] = field(default_factory=lambda: [0.5])
    
    # Horror
    jump_scare_triggered: bool = False
    jump_scare_phase: int = 0  # Phase when jump-scare triggers
    _screen_shake_intensity: float = 0.0
    _screen_shake_duration: float = 0.0
    _screen_shake_timer: float = 0.0
    
    # Attack patterns
    _attack_cooldown: float = 2.0
    _attack_timer: float = 0.0
    _phase_transition_timer: float = 0.0
    _phase_transition_duration: float = 1.5
    
    # Defeat sequence
    _death_animation_timer: float = 0.0
    _death_animation_duration: float = 5.0
    
    # Intro
    _intro_complete: bool = False
    _intro_timer: float = 0.0
    _intro_duration: float = 3.0
    
    # References
    _event_system: EventSystem = field(default_factory=EventSystem, repr=False)
    _player_ref: Optional[object] = field(default=None, repr=False)
    
    # Drop table
    guaranteed_drops: List[str] = field(default_factory=list)  # Always drops
    random_drops: Dict[str, float] = field(default_factory=dict)  # Chance-based
    
    def __post_init__(self) -> None:
        """Initialize after creation."""
        self.max_hp = self.hp
        logger.info(f"Boss created: {self.boss_name} (HP={self.hp}, phases={self.total_phases})")
    
    # ==================== PHASE SYSTEM ====================
    
    @abstractmethod
    def update(self, delta_time: float, player: Optional[object] = None) -> None:
        """
        Update boss each frame.
        
        Args:
            delta_time: Time since last frame
            player: Reference to player for attacks
        """
        pass
    
    @abstractmethod
    def take_damage(self, damage: int, hit_x: float, hit_y: float) -> bool:
        """
        Register damage on the boss.
        
        Args:
            damage: Amount of damage
            hit_x, hit_y: Where the boss was hit
            
        Returns:
            True if damage was applied (hit weak point or vulnerable area)
        """
        pass
    
    @abstractmethod
    def get_hitbox(self) -> Tuple[float, float, float, float]:
        """
        Get the boss's collision hitbox.
        
        Returns:
            (x, y, width, height)
        """
        pass
    
    # ==================== PHASE MANAGEMENT ====================
    
    def check_phase_transition(self) -> bool:
        """
        Check if boss should transition to next phase.
        
        Returns:
            True if phase changed
        """
        hp_percentage = self.hp / self.max_hp
        
        for i, threshold in enumerate(self.phase_thresholds):
            phase_num = i + 2  # Phase 2, 3, etc.
            if hp_percentage <= threshold and self.current_phase < phase_num:
                self._transition_to_phase(phase_num)
                return True
        
        return False
    
    def _transition_to_phase(self, new_phase: int) -> None:
        """
        Handle phase transition.
        
        Args:
            new_phase: The phase to transition to
        """
        old_phase = self.current_phase
        self.current_phase = new_phase
        self._phase_transition_timer = self._phase_transition_duration
        
        logger.warning(
            f"Boss {self.boss_name}: Phase {old_phase} → Phase {new_phase}"
        )
        
        # Screen shake on transition
        self._screen_shake_intensity = 5.0
        self._screen_shake_duration = 0.5
        self._screen_shake_timer = 0.5
        
        self._event_system.emit(
            GameEvent.BOSS_PHASE_CHANGED,
            boss_name=self.boss_name,
            old_phase=old_phase,
            new_phase=new_phase,
            hp_percentage=(self.hp / self.max_hp) * 100
        )
        
        # Check for jump-scare
        if self.jump_scare_phase == new_phase and not self.jump_scare_triggered:
            self._trigger_jumpscare()
        
        # Reset attack patterns
        self._attack_timer = self._attack_cooldown
    
    # ==================== WEAK POINT SYSTEM ====================
    
    def expose_weak_point(self, duration: float = 2.0) -> None:
        """
        Expose the boss's weak point.
        
        Args:
            duration: How long the weak point stays exposed
        """
        self.weak_point_active = True
        self._weak_point_timer = duration
        self._weak_point_on_cooldown = False
        
        # Position weak point (override in subclasses)
        self.weak_point_x = self.x + self.width / 2 - self.weak_point_width / 2
        self.weak_point_y = self.y + self.height / 2 - self.weak_point_height / 2
        
        logger.debug(f"Boss {self.boss_name}: Weak point exposed!")
        self._event_system.emit(
            GameEvent.BOSS_WEAK_POINT_EXPOSED,
            boss_name=self.boss_name,
            x=self.weak_point_x,
            y=self.weak_point_y,
            duration=duration
        )
    
    def hide_weak_point(self) -> None:
        """Hide the boss's weak point."""
        self.weak_point_active = False
        self._weak_point_timer = 0.0
        self._weak_point_on_cooldown = True
        self._weak_point_cooldown = 4.0
        logger.debug(f"Boss {self.boss_name}: Weak point hidden")
    
    def update_weak_point(self, delta_time: float) -> None:
        """
        Update weak point timer.
        
        Args:
            delta_time: Time since last frame
        """
        if self.weak_point_active:
            self._weak_point_timer -= delta_time
            if self._weak_point_timer <= 0:
                self.hide_weak_point()
        
        if self._weak_point_on_cooldown:
            self._weak_point_cooldown -= delta_time
            if self._weak_point_cooldown <= 0:
                self._weak_point_on_cooldown = False
    
    def is_hit_on_weak_point(self, x: float, y: float) -> bool:
        """
        Check if a point hits the weak point.
        
        Args:
            x, y: Hit position
            
        Returns:
            True if hit the weak point
        """
        if not self.weak_point_active:
            return False
        
        return (
            self.weak_point_x <= x <= self.weak_point_x + self.weak_point_width and
            self.weak_point_y <= y <= self.weak_point_y + self.weak_point_height
        )
    
    # ==================== COMBAT ====================
    
    def die(self) -> None:
        """Handle boss death."""
        self.is_alive = False
        self._death_animation_timer = self._death_animation_duration
        
        logger.info(f"BOSS DEFEATED: {self.boss_name}!")
        
        # Drop items
        self._roll_drops()
        
        # Screen shake
        self._screen_shake_intensity = 15.0
        self._screen_shake_duration = 2.0
        self._screen_shake_timer = 2.0
        
        self._event_system.emit(
            GameEvent.BOSS_DEFEATED,
            boss_name=self.boss_name,
            stage_id=self.stage_id,
            score=self.score_value,
            position=(self.x, self.y)
        )
    
    def _roll_drops(self) -> None:
        """Roll for guaranteed and random drops."""
        # Guaranteed drops
        for item_symbol in self.guaranteed_drops:
            self._event_system.emit(
                GameEvent.ITEM_SPAWNED,
                item_symbol=item_symbol,
                x=self.x + self.width / 2,
                y=self.y + self.height / 2,
            )
            logger.info(f"Boss {self.boss_name} dropped: {item_symbol} (guaranteed)")
        
        # Random drops
        import random
        for item_symbol, drop_rate in self.random_drops.items():
            if random.random() < drop_rate:
                self._event_system.emit(
                    GameEvent.ITEM_SPAWNED,
                    item_symbol=item_symbol,
                    x=self.x + self.width / 2 + random.uniform(-50, 50),
                    y=self.y + self.height / 2 + random.uniform(-20, 20),
                )
                logger.info(f"Boss {self.boss_name} dropped: {item_symbol} (random)")
    
    def get_damage_multiplier(self) -> float:
        """Get damage multiplier. Weak point = 2x damage."""
        return 2.0 if self.weak_point_active else 1.0
    
    # ==================== HORROR ====================
    
    def _trigger_jumpscare(self) -> None:
        """Trigger the boss's jump-scare event."""
        self.jump_scare_triggered = True
        
        logger.warning(f"Boss {self.boss_name}: JUMPSCARE TRIGGERED!")
        
        self._event_system.emit(
            GameEvent.JUMPSCARE_TRIGGERED,
            boss_name=self.boss_name,
            stage_id=self.stage_id,
            phase=self.current_phase,
        )
    
    def trigger_screen_shake(self, intensity: float, duration: float) -> None:
        """
        Trigger a screen shake effect.
        
        Args:
            intensity: Shake intensity (0-20)
            duration: Shake duration in seconds
        """
        self._screen_shake_intensity = intensity
        self._screen_shake_duration = duration
        self._screen_shake_timer = duration
        
        self._event_system.emit(
            GameEvent.SCREEN_SHAKE,
            intensity=intensity,
            duration=duration
        )
    
    def get_screen_shake(self) -> Tuple[float, float]:
        """
        Get current screen shake offset.
        
        Returns:
            (offset_x, offset_y) in pixels
        """
        if self._screen_shake_timer <= 0:
            return (0.0, 0.0)
        
        import random
        self._screen_shake_timer -= 0.016  # ~60fps
        
        intensity = (self._screen_shake_timer / self._screen_shake_duration) * self._screen_shake_intensity
        
        offset_x = random.uniform(-intensity, intensity)
        offset_y = random.uniform(-intensity, intensity)
        
        return (offset_x, offset_y)
    
    # ==================== ANIMATION ====================
    
    def update_animation(self, delta_time: float) -> None:
        """
        Advance animation frame.
        
        Args:
            delta_time: Time since last frame
        """
        self.animation_timer += delta_time
        frame_duration = 1.0 / self.animation_fps
        
        if self.animation_timer >= frame_duration:
            self.animation_timer -= frame_duration
            self.animation_frame = (
                (self.animation_frame + 1) % self.total_animation_frames
            )
    
    def get_sprite_key(self) -> str:
        """Get sprite key for rendering."""
        return f"boss{self.stage_id}"
    
    # ==================== UTILITY ====================
    
    def get_position(self) -> Tuple[float, float]:
        """Get current position."""
        return (self.x, self.y)
    
    def get_center(self) -> Tuple[float, float]:
        """Get center position."""
        return (self.x + self.width / 2, self.y + self.height / 2)
    
    def get_hp_percentage(self) -> float:
        """Get HP as percentage (0.0-1.0)."""
        return max(0.0, self.hp / self.max_hp)
    
    def is_intro_complete(self) -> bool:
        """Check if intro animation is complete."""
        return self._intro_complete
    
    def is_death_animation_complete(self) -> bool:
        """Check if death animation is complete."""
        return not self.is_alive and self._death_animation_timer <= 0
    
    def get_display_name(self) -> str:
        """Get boss display name with phase."""
        if not self.is_alive:
            return f"{self.boss_name} - ĐÃ BỊ TIÊU DIỆT"
        return f"{self.boss_name} - Phase {self.current_phase}/{self.total_phases}"
    
    def to_dict(self) -> dict:
        return {
            "name": self.boss_name,
            "x": round(self.x, 1),          
            "y": round(self.y, 1),          
            "width": self.width,            
            "height": self.height,          
            "hp": self.hp,
            "max_hp": self.max_hp,
            "hp_percentage": self.get_hp_percentage(),
            "phase": self.current_phase,
            "total_phases": self.total_phases,
            "is_alive": self.is_alive,
            "weak_point_active": self.weak_point_active,
            "weak_point_x": self.weak_point_x,       
            "weak_point_y": self.weak_point_y,       
            "weak_point_width": self.weak_point_width, 
            "weak_point_height": self.weak_point_height,
            "animation": self.animation_name,        
            "animation_frame": self.animation_frame, 
            "position": (round(self.x, 1), round(self.y, 1)),
        }