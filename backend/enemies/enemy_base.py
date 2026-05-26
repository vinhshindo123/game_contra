"""
Abstract Base Class for all enemies in CONTRA: HỒNG THỦY KÝ SINH.
Defines the interface and common behavior for all enemy types.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import logging
import random

from backend.config import (
    EnemyType,
    PLAYER_SPRITE_WIDTH,
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
)
from backend.core.event_system import EventSystem, GameEvent
from backend.core.state_machine import StateMachine, State

logger = logging.getLogger(__name__)


class EnemyState:
    """Enum-like class for enemy states (can be used with StateMachine)."""
    IDLE = "idle"
    PATROL = "patrol"
    CHASE = "chase"
    ATTACK = "attack"
    HURT = "hurt"
    DEATH = "death"
    SPAWNING = "spawning"


@dataclass
class EnemyBase(ABC):
    """
    Abstract base class for all enemies.
    
    Common behavior:
    - State machine: IDLE → PATROL → CHASE → ATTACK → HURT → DEATH
    - Takes damage and dies
    - Drops items on death
    - Can be knocked back
    - Renders with sprite animation
    
    Attributes:
        x, y: Position (top-left of sprite)
        vx, vy: Velocity
        width, height: Sprite dimensions
        hp, max_hp: Health
        damage: Contact damage to player
        speed: Movement speed
        enemy_type: EnemyType identifier
        state: Current state name
        is_alive: Whether enemy is active
        is_on_screen: Whether enemy is visible
        facing_right: Direction facing
        score_value: Points awarded on kill
        animation_name: Current animation key
        animation_frame: Current frame number
        animation_timer: Frame timer
        drop_table: Dict of item drop rates
    """
    
    # Position & Physics
    x: float = 0.0
    y: float = 0.0
    vx: float = 0.0
    vy: float = 0.0
    width: int = 48
    height: int = 48
    
    # Stats
    hp: int = 2
    max_hp: int = 2
    damage: int = 1
    speed: float = 2.0
    enemy_type: EnemyType = EnemyType.SOLDIER
    
    # State
    state: str = EnemyState.IDLE
    is_alive: bool = True
    is_active: bool = True
    is_on_screen: bool = False
    facing_right: bool = True
    spawn_protection: float = 0.3  # Seconds of invulnerability after spawn
    
    # Scoring
    score_value: int = 100
    
    # Animation
    animation_name: str = "idle"
    animation_frame: int = 0
    animation_timer: float = 0.0
    animation_fps: float = 6.0
    total_animation_frames: int = 3
    
    # AI
    aggro_range: float = 300.0  # Distance to detect player
    attack_range: float = 100.0  # Distance to start attacking
    attack_cooldown: float = 1.5  # Seconds between attacks
    _attack_timer: float = 0.0
    _spawn_timer: float = 0.0
    
    # Patrol
    patrol_left: float = 0.0
    patrol_right: float = 0.0
    _patrol_direction: int = 1  # 1 = right, -1 = left
    
    # Drop table
    drop_table: Dict[str, float] = field(default_factory=dict)
    
    # Internal
    _event_system: EventSystem = field(default_factory=EventSystem, repr=False)
    _state_machine: Optional[StateMachine] = field(default=None, repr=False)
    _player_ref: Optional[object] = field(default=None, repr=False)
    
    def __post_init__(self) -> None:
        """Initialize after dataclass creation."""
        self.max_hp = self.hp
        self._setup_state_machine()
        self._spawn_timer = self.spawn_protection
        logger.debug(f"Enemy created: type={self.enemy_type.name}, hp={self.hp}")
    
    def _setup_state_machine(self) -> None:
        """Configure the enemy state machine."""
        self._state_machine = StateMachine[str](f"Enemy_{self.enemy_type.name}")
        
        # Add states
        self._state_machine.add_state(
            EnemyState.IDLE,
            self._create_state(EnemyState.IDLE)
        )
        self._state_machine.add_state(
            EnemyState.PATROL,
            self._create_state(EnemyState.PATROL)
        )
        self._state_machine.add_state(
            EnemyState.CHASE,
            self._create_state(EnemyState.CHASE)
        )
        self._state_machine.add_state(
            EnemyState.ATTACK,
            self._create_state(EnemyState.ATTACK)
        )
        self._state_machine.add_state(
            EnemyState.HURT,
            self._create_state(EnemyState.HURT)
        )
        self._state_machine.add_state(
            EnemyState.DEATH,
            self._create_state(EnemyState.DEATH)
        )
        
        # Initial state
        self._state_machine.set_initial_state(EnemyState.IDLE)
    
    def _create_state(self, state_name: str) -> State:
        """Create a state for the state machine."""
        enemy = self
        
        class EnemyBehaviorState(State):
            def __init__(self, name):
                super().__init__(name)
            
            def enter(self, previous_state=None, **kwargs):
                enemy.state = state_name
                enemy.animation_name = state_name
                enemy.animation_frame = 0
                if state_name == EnemyState.DEATH:
                    enemy.vx = 0
                    enemy.vy = -3  # Small bounce
            
            def exit(self, next_state=None):
                pass
            
            def update(self, delta_time):
                enemy._update_state_behavior(delta_time)
        
        return EnemyBehaviorState(state_name)
    
    @abstractmethod
    def _update_state_behavior(self, delta_time: float) -> None:
        """
        Update behavior based on current state.
        Must be implemented by each enemy type.
        
        Args:
            delta_time: Time since last frame
        """
        pass
    
    # ==================== COMBAT ====================
    
    def take_damage(self, damage: int, source: str = "bullet") -> None:
        """
        Take damage from a source.
        
        Args:
            damage: Amount of damage
            source: What caused the damage
        """
        if not self.is_alive:
            return
        
        # Spawn protection
        if self._spawn_timer > 0:
            return
        
        self.hp -= damage
        logger.debug(
            f"Enemy {self.enemy_type.name} took {damage} damage "
            f"({source}): hp={self.hp}/{self.max_hp}"
        )
        
        self._event_system.emit(
            GameEvent.ENEMY_DAMAGED,
            enemy_type=self.enemy_type.name,
            damage=damage,
            hp_remaining=self.hp,
            position=(self.x, self.y)
        )
        
        if self.hp <= 0:
            self.die()
        else:
            # Hurt state
            self._state_machine.force_transition(EnemyState.HURT)
    
    def die(self) -> None:
        """Handle enemy death."""
        self.is_alive = False
        self.hp = 0
        self.vx = 0
        self._state_machine.force_transition(EnemyState.DEATH)
        
        logger.info(
            f"Enemy {self.enemy_type.name} died at ({self.x:.0f}, {self.y:.0f})"
        )
        
        # Drop items
        self._roll_drops()
        
        # Emit event
        self._event_system.emit(
            GameEvent.ENEMY_KILLED,
            enemy_type=self.enemy_type.name,
            position=(self.x, self.y),
            score=self.score_value
        )
    
    def _roll_drops(self) -> None:
        """Roll for item drops based on drop table."""
        if not self.drop_table:
            return
        
        for item_symbol, drop_rate in self.drop_table.items():
            if random.random() < drop_rate:
                logger.info(
                    f"Enemy {self.enemy_type.name} dropped: {item_symbol}"
                )
                self._event_system.emit(
                    GameEvent.ITEM_SPAWNED,
                    item_symbol=item_symbol,
                    x=self.x + self.width / 2,
                    y=self.y + self.height / 2,
                )
                break  # Only one drop per enemy
    
    def knockback(self, direction_x: float, force: float = 3.0) -> None:
        """
        Apply knockback to enemy.
        
        Args:
            direction_x: Direction of knockback (-1 or 1)
            force: Knockback strength
        """
        self.vx = direction_x * force
        self.vy = -2.0
    
    # ==================== AI ====================
    
    def distance_to_player(self) -> float:
        """
        Calculate distance to player.
        
        Returns:
            Distance in pixels, or 9999 if no player reference
        """
        if not self._player_ref:
            return 9999.0
        
        import math
        px, py = self._player_ref.get_center()
        ex = self.x + self.width / 2
        ey = self.y + self.height / 2
        return math.sqrt((px - ex)**2 + (py - ey)**2)
    
    def direction_to_player(self) -> Tuple[float, float]:
        """
        Get normalized direction vector to player.
        
        Returns:
            (dx, dy) normalized
        """
        if not self._player_ref:
            return (1.0, 0.0)
        
        import math
        px, py = self._player_ref.get_center()
        ex = self.x + self.width / 2
        ey = self.y + self.height / 2
        
        dx = px - ex
        dy = py - ey
        length = math.sqrt(dx**2 + dy**2)
        
        if length == 0:
            return (1.0, 0.0)
        
        return (dx / length, dy / length)
    
    def can_see_player(self) -> bool:
        """Check if player is within aggro range."""
        return self.distance_to_player() <= self.aggro_range
    
    def can_attack_player(self) -> bool:
        """Check if player is within attack range."""
        return self.distance_to_player() <= self.attack_range
    
    # ==================== MOVEMENT ====================
    
    def move_toward_player(self, delta_time: float) -> None:
        """
        Move toward the player.
        
        Args:
            delta_time: Time since last frame
        """
        if not self._player_ref:
            return
        
        dx, _ = self.direction_to_player()
        self.vx = dx * self.speed
        self.facing_right = dx > 0
        self.x += self.vx * delta_time * 60
    
    def patrol(self, delta_time: float) -> None:
        """
        Patrol between left and right boundaries.
        
        Args:
            delta_time: Time since last frame
        """
        self.vx = self._patrol_direction * self.speed * 0.5
        self.x += self.vx * delta_time * 60
        
        # Reverse at boundaries
        if self.x <= self.patrol_left:
            self.x = self.patrol_left
            self._patrol_direction = 1
            self.facing_right = True
        elif self.x + self.width >= self.patrol_right:
            self.x = self.patrol_right - self.width
            self._patrol_direction = -1
            self.facing_right = False
    
    # ==================== UPDATE ====================
    
    def update(self, delta_time: float, player: Optional[object] = None) -> None:
        """
        Update enemy each frame.
        
        Args:
            delta_time: Time since last frame
            player: Reference to player for AI
        """
        if not self.is_active:
            return
        
        self._player_ref = player
        
        # Spawn protection countdown
        if self._spawn_timer > 0:
            self._spawn_timer -= delta_time
        
        # Attack cooldown
        if self._attack_timer > 0:
            self._attack_timer -= delta_time
        
        # Update animation
        self._update_animation(delta_time)
        
        # Update state machine
        if self._state_machine:
            self._state_machine.update(delta_time)
    
    def _update_animation(self, delta_time: float) -> None:
        """Advance animation frame."""
        self.animation_timer += delta_time
        frame_duration = 1.0 / self.animation_fps
        
        if self.animation_timer >= frame_duration:
            self.animation_timer -= frame_duration
            self.animation_frame = (
                (self.animation_frame + 1) % self.total_animation_frames
            )
    
    # ==================== UTILITY ====================
    
    def get_position(self) -> Tuple[float, float]:
        """Get current position."""
        return (self.x, self.y)
    
    def get_center(self) -> Tuple[float, float]:
        """Get center position."""
        return (self.x + self.width / 2, self.y + self.height / 2)
    
    def get_hitbox(self) -> Tuple[float, float, float, float]:
        """Get collision hitbox (x, y, width, height)."""
        return (self.x, self.y, self.width, self.height)
    
    def get_sprite_key(self) -> str:
        """Get sprite key for rendering."""
        return f"enemy_{self.enemy_type.name.lower()}"
    
    def is_dead(self) -> bool:
        """Check if enemy is dead."""
        return not self.is_alive
    
    def set_patrol_bounds(self, left: float, right: float) -> None:
        """Set patrol boundaries."""
        self.patrol_left = left
        self.patrol_right = right
    
    def reset(
        self,
        x: float,
        y: float,
        patrol_left: float = 0,
        patrol_right: float = 0
    ) -> None:
        """
        Reset enemy for reuse (object pooling).
        
        Args:
            x, y: New position
            patrol_left, patrol_right: Patrol bounds
        """
        self.x = x
        self.y = y
        self.vx = 0.0
        self.vy = 0.0
        self.hp = self.max_hp
        self.is_alive = True
        self.is_active = True
        self.state = EnemyState.IDLE
        self.animation_name = "idle"
        self.animation_frame = 0
        self.animation_timer = 0.0
        self._attack_timer = 0.0
        self._spawn_timer = self.spawn_protection
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        
        if self._state_machine:
            self._state_machine.reset()
            self._setup_state_machine()
        
        logger.debug(f"Enemy reset: type={self.enemy_type.name} at ({x}, {y})")
    
    def to_dict(self) -> dict:
        """Serialize enemy state."""
        return {
            "type": self.enemy_type.name,
            "x": round(self.x, 1),
            "y": round(self.y, 1),
            "width": self.width,        # ← THÊM
            "height": self.height, 
            "hp": self.hp,
            "max_hp": self.max_hp,
            "state": self.state,
            "is_alive": self.is_alive,
            "facing_right": self.facing_right,
            "animation": self.animation_name,
        }