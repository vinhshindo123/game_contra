"""
Player class for CONTRA: HỒNG THỦY KÝ SINH.
Represents the main character (Zane/Nova) with health, position, weapons, and infection.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import logging

from backend.config import (
    PLAYER_MAX_HEALTH,
    PLAYER_MOVE_SPEED,
    PLAYER_JUMP_FORCE,
    PLAYER_GRAVITY,
    PLAYER_MAX_WEAPONS,
    PLAYER_INVINCIBLE_TIME,
    PLAYER_SPRITE_WIDTH,
    PLAYER_SPRITE_HEIGHT,
    PLAYER_HITBOX_WIDTH,
    PLAYER_HITBOX_HEIGHT,
    INFECTION_MAX,
    INFECTION_STAGE_1_THRESHOLD,
    INFECTION_STAGE_2_THRESHOLD,
    INFECTION_STAGE_3_THRESHOLD,
    PlayerState,
    PlayerFacing,
    WeaponType,
    InfectionStage,
    SPRITE_PATHS,
    SPRITE_FRAME_DATA,
)
from backend.core.event_system import EventSystem, GameEvent

logger = logging.getLogger(__name__)


@dataclass
class Player:
    """
    Main player character class.
    
    Handles:
    - Position and physics (movement, jumping, gravity)
    - Health and lives (classic Contra: 1 hit death unless barrier)
    - Infection/parasite level (core horror mechanic)
    - Weapon inventory (max 2 weapons)
    - Animation state tracking
    - Invincibility frames after hit/respawn
    
    Attributes:
        x, y: Position coordinates (top-left of sprite)
        vx, vy: Velocity (pixels per frame)
        width, height: Sprite dimensions
        hitbox_width, hitbox_height: Collision hitbox dimensions
        health: Current health (1 = alive in classic mode)
        lives: Remaining lives
        infection: Parasite infection level (0-100)
        state: Current player state
        facing: Direction player is facing
        is_grounded: Whether player is on ground
        is_invincible: Temporary invincibility after hit
        current_weapon_index: Index into weapons list
        weapons: List of owned WeaponType
        has_barrier: Whether barrier shield is active
        bombs: Number of screen-clearing bombs
        animation_name: Current animation key for sprite renderer
        animation_frame: Current frame number
        animation_timer: Timer for frame advancement
    """
    
    # ==================== POSITION & PHYSICS ====================
    x: float = 100.0
    y: float = 200.0
    vx: float = 0.0
    vy: float = 0.0
    width: int = PLAYER_SPRITE_WIDTH
    height: int = PLAYER_SPRITE_HEIGHT
    hitbox_width: int = PLAYER_HITBOX_WIDTH
    hitbox_height: int = PLAYER_HITBOX_HEIGHT
    
    # ==================== STATS ====================
    health: int = PLAYER_MAX_HEALTH
    lives: int = 3
    infection: float = 0.0
    
    # ==================== STATE ====================
    state: PlayerState = PlayerState.IDLE
    facing: PlayerFacing = PlayerFacing.RIGHT
    is_grounded: bool = False
    is_invincible: bool = False
    invincible_timer: float = 0.0
    
    # ==================== WEAPONS ====================
    current_weapon_index: int = 0
    weapons: List[WeaponType] = field(default_factory=lambda: [WeaponType.DEFAULT])
    has_barrier: bool = False
    bombs: int = 0
    
    # ==================== ANIMATION ====================
    animation_name: str = "idle"
    animation_frame: int = 0
    animation_timer: float = 0.0
    animation_fps: float = 5.0
    
    # ==================== INFECTION TRACKING ====================
    infection_stage: InfectionStage = InfectionStage.CLEAN
    _parasite_bug_active: bool = False
    _bug_timer: float = 0.0
    
    # ==================== INTERNAL ====================
    _event_system: EventSystem = field(default_factory=EventSystem, repr=False)
    _spawn_point: Tuple[float, float] = (100.0, 200.0)
    
    def __post_init__(self) -> None:
        """Initialize after dataclass creation."""
        self._spawn_point = (self.x, self.y)
        logger.info(f"Player created at spawn point ({self.x}, {self.y})")
    
    # ==================== MOVEMENT ====================
    
    def move(self, direction: float) -> None:
        """
        Move the player horizontally.
        
        Args:
            direction: -1.0 (full left) to 1.0 (full right), 0.0 = stop
        """
        if self.state in [PlayerState.DEAD, PlayerState.TRANSFORMED]:
            return
        
        # Apply infection jitter in stage 3
        if self.infection_stage == InfectionStage.STAGE_3:
            import random
            direction += random.uniform(-0.1, 0.1)
        
        self.vx = direction * PLAYER_MOVE_SPEED
        
        if direction > 0.1:
            self.facing = PlayerFacing.RIGHT
            if self.is_grounded:
                self.state = PlayerState.RUNNING
            self.animation_name = "run"
        elif direction < -0.1:
            self.facing = PlayerFacing.LEFT
            if self.is_grounded:
                self.state = PlayerState.RUNNING
            self.animation_name = "run"
        else:
            if self.is_grounded:
                self.state = PlayerState.IDLE
                self.animation_name = "idle"
        
        # Update position
        self.x += self.vx
        
        # Clamp to screen bounds
        self.x = max(0, min(self.x, 426 - self.width))  # VIRTUAL_WIDTH = 426
        
        self._event_system.emit(
            GameEvent.PLAYER_MOVED,
            x=self.x, y=self.y, direction=direction
        )
    
    def jump(self) -> None:
        """Make the player jump (only if grounded)."""
        if not self.is_grounded:
            return
        if self.state in [PlayerState.DEAD, PlayerState.TRANSFORMED]:
            return
        
        self.vy = PLAYER_JUMP_FORCE  # Negative = upward
        self.is_grounded = False
        self.state = PlayerState.JUMPING
        self.animation_name = "jump"
        self.animation_frame = 0
        
        logger.debug(f"Player jumped! vy={self.vy}")
        self._event_system.emit(GameEvent.PLAYER_JUMPED, x=self.x, y=self.y)
    
    def apply_gravity(self, delta_time: float) -> None:
        """
        Apply gravity and update vertical position.
        
        Args:
            delta_time: Time since last frame in seconds
        """
        if not self.is_grounded:
            self.vy += PLAYER_GRAVITY * delta_time * 60  # Normalize to 60fps
            self.y += self.vy
            
            if self.vy > 0:
                self.state = PlayerState.FALLING
                self.animation_name = "jump"
                self.animation_frame = 1  # Falling frame
    
    def land(self, ground_y: float) -> None:
        """
        Land the player on ground.
        
        Args:
            ground_y: Y position of the ground surface
        """
        self.y = ground_y - self.height
        self.vy = 0.0
        self.is_grounded = True
        
        if self.state not in [PlayerState.DEAD, PlayerState.TRANSFORMED, PlayerState.HURT]:
            self.state = PlayerState.IDLE
            self.animation_name = "idle"
        
        logger.debug(f"Player landed at y={self.y}")
        self._event_system.emit(GameEvent.PLAYER_LANDED, x=self.x, y=self.y)
    
    # ==================== COMBAT ====================
    
    def take_damage(self, source: str = "unknown") -> None:
        """
        Handle player taking damage.
        Classic Contra style: 1 hit death unless barrier or invincible.
        
        Args:
            source: What caused the damage (for logging)
        """
        if self.is_invincible:
            logger.debug(f"Damage ignored (invincible): {source}")
            return
        
        if self.state in [PlayerState.DEAD, PlayerState.TRANSFORMED]:
            return
        
        # Barrier absorbs one hit
        if self.has_barrier:
            self.has_barrier = False
            self.is_invincible = True
            self.invincible_timer = PLAYER_INVINCIBLE_TIME
            logger.info(f"Barrier absorbed damage from: {source}")
            self._event_system.emit(
                GameEvent.PLAYER_HIT,
                barrier_absorbed=True,
                source=source,
                health_remaining=self.health
            )
            return
        
        # Take fatal damage
        self.health = 0
        self.state = PlayerState.HURT
        self.animation_name = "hurt"
        logger.info(f"Player hit by: {source}")
        self._event_system.emit(
            GameEvent.PLAYER_HIT,
            barrier_absorbed=False,
            source=source,
            health_remaining=0
        )
        self.die()
    
    def die(self) -> None:
        """Handle player death sequence."""
        self.state = PlayerState.DEAD
        self.animation_name = "death"
        self.animation_frame = 0
        self.animation_fps = SPRITE_FRAME_DATA.get("player_death", {}).get("fps", 10)
        self.vy = -3.0  # Small bounce up
        
        logger.info(f"Player died! Lives remaining: {self.lives}")
        self._event_system.emit(
            GameEvent.PLAYER_DIED,
            lives_remaining=self.lives,
            position=(self.x, self.y)
        )
    
    def respawn(self, x: Optional[float] = None, y: Optional[float] = None) -> None:
        """
        Respawn player after death.
        
        Args:
            x: Respawn X position (uses spawn point if None)
            y: Respawn Y position (uses spawn point if None)
        """
        spawn_x = x if x is not None else self._spawn_point[0]
        spawn_y = y if y is not None else self._spawn_point[1]
        
        self.x = spawn_x
        self.y = spawn_y
        self.vx = 0.0
        self.vy = 0.0
        self.health = PLAYER_MAX_HEALTH
        self.infection = 0.0
        self.infection_stage = InfectionStage.CLEAN
        self.state = PlayerState.IDLE
        self.facing = PlayerFacing.RIGHT
        self.is_grounded = False
        self.is_invincible = True
        self.invincible_timer = PLAYER_INVINCIBLE_TIME
        self.animation_name = "idle"
        self.animation_frame = 0
        self.current_weapon_index = 0
        self.weapons = [WeaponType.DEFAULT]
        self.has_barrier = False
        self._parasite_bug_active = False
        
        logger.info(f"Player respawned at ({self.x}, {self.y})")
        self._event_system.emit(
            GameEvent.PLAYER_RESPAWNED,
            x=self.x, y=self.y, lives_remaining=self.lives
        )
    
    def set_spawn_point(self, x: float, y: float) -> None:
        """
        Set the respawn point (used at checkpoints).
        
        Args:
            x: Spawn X
            y: Spawn Y
        """
        self._spawn_point = (x, y)
        logger.debug(f"Spawn point set to ({x}, {y})")
        self._event_system.emit(GameEvent.CHECKPOINT_REACHED, x=x, y=y)
    
    # ==================== INFECTION SYSTEM ====================
    
    def add_infection(self, amount: float, reason: str = "unknown") -> None:
        """
        Increase parasite infection level.
        
        Args:
            amount: Amount to add (0-100)
            reason: Why infection increased (for logging)
        """
        if self.state in [PlayerState.DEAD, PlayerState.TRANSFORMED]:
            return
        
        old_infection = self.infection
        self.infection = min(self.infection + amount, INFECTION_MAX)
        
        logger.debug(
            f"Infection +{amount} ({reason}): {old_infection:.1f}% → {self.infection:.1f}%"
        )
        
        self._event_system.emit(
            GameEvent.INFECTION_CHANGED,
            old_value=old_infection,
            new_value=self.infection,
            reason=reason
        )
        
        # Check stage transitions
        self._check_infection_stage(old_infection)
        
        # Check transformation (100%)
        if self.infection >= INFECTION_MAX:
            self._transform()
    
    def reduce_infection(self, amount: float) -> None:
        """
        Reduce parasite infection level.
        
        Args:
            amount: Amount to reduce
        """
        old_infection = self.infection
        old_stage = self.infection_stage
        self.infection = max(self.infection - amount, 0.0)
        
        logger.info(
            f"Infection reduced by {amount}: {old_infection:.1f}% → {self.infection:.1f}%"
        )
        
        self._event_system.emit(
            GameEvent.INFECTION_CHANGED,
            old_value=old_infection,
            new_value=self.infection,
            reason="cure"
        )
        
        # Re-check stage
        self.infection_stage = self._calculate_infection_stage()
        if self.infection_stage != old_stage:
            self._event_system.emit(
                GameEvent.INFECTION_STAGE_CHANGED,
                old_stage=old_stage,
                new_stage=self.infection_stage
            )
            self._event_system.emit(GameEvent.INFECTION_STABILIZED)
    
    def _check_infection_stage(self, old_infection: float) -> None:
        """Check and emit infection stage changes."""
        new_stage = self._calculate_infection_stage()
        
        if new_stage != self.infection_stage:
            old_stage = self.infection_stage
            self.infection_stage = new_stage
            
            logger.warning(
                f"Infection stage changed: {old_stage.name} → {new_stage.name}"
            )
            
            self._event_system.emit(
                GameEvent.INFECTION_STAGE_CHANGED,
                old_stage=old_stage,
                new_stage=new_stage,
                infection_value=self.infection
            )
            
            if new_stage == InfectionStage.STAGE_3:
                self._event_system.emit(GameEvent.INFECTION_CRITICAL)
    
    def _calculate_infection_stage(self) -> InfectionStage:
        """Determine infection stage based on current level."""
        if self.infection >= INFECTION_MAX:
            return InfectionStage.TRANSFORMED
        elif self.infection >= INFECTION_STAGE_3_THRESHOLD:
            return InfectionStage.STAGE_3
        elif self.infection >= INFECTION_STAGE_2_THRESHOLD:
            return InfectionStage.STAGE_2
        elif self.infection >= INFECTION_STAGE_1_THRESHOLD:
            return InfectionStage.STAGE_1
        else:
            return InfectionStage.CLEAN
    
    def _transform(self) -> None:
        """Transform into a Red Talon monster (100% infection game over)."""
        self.state = PlayerState.TRANSFORMED
        self.animation_name = "infected"
        self.health = 0
        logger.critical("PLAYER TRANSFORMED INTO RED TALON MONSTER!")
        self._event_system.emit(
            GameEvent.PLAYER_TRANSFORMED,
            position=(self.x, self.y)
        )
        self._event_system.emit(GameEvent.GAME_OVER, reason="transformation")
    
    # ==================== PARASITE BUG ====================
    
    def spawn_parasite_bug(self) -> None:
        """A parasite bug lands on the player's face."""
        if self._parasite_bug_active:
            return
        self._parasite_bug_active = True
        self._bug_timer = 2.0  # 2 seconds to shake off
        logger.warning("Parasite bug on player's face!")
        self._event_system.emit(GameEvent.PARASITE_BUG_APPEARED)
    
    def shake_off_bug(self) -> None:
        """Successfully shake off the parasite bug."""
        if not self._parasite_bug_active:
            return
        self._parasite_bug_active = False
        self._bug_timer = 0.0
        logger.info("Parasite bug shaken off!")
        self._event_system.emit(GameEvent.PARASITE_BUG_SHAKEN_OFF)
    
    def update_bug_timer(self, delta_time: float) -> None:
        """
        Update the parasite bug timer. If time runs out, player takes infection damage.
        
        Args:
            delta_time: Time since last frame
        """
        if not self._parasite_bug_active:
            return
        
        self._bug_timer -= delta_time
        if self._bug_timer <= 0:
            self._parasite_bug_active = False
            self.add_infection(
                INFECTION_MAX * 0.15,  # 15% from config
                reason="parasite_bug_timeout"
            )
            logger.warning("Failed to shake off parasite bug!")
            self._event_system.emit(GameEvent.PARASITE_BUG_FAILED)
    
    # ==================== WEAPONS ====================
    
    def switch_weapon(self) -> Optional[WeaponType]:
        """
        Switch to the next available weapon.
        
        Returns:
            The newly selected WeaponType, or None if only one weapon
        """
        if len(self.weapons) <= 1:
            return None
        
        self.current_weapon_index = (
            (self.current_weapon_index + 1) % len(self.weapons)
        )
        new_weapon = self.weapons[self.current_weapon_index]
        logger.debug(f"Weapon switched to: {new_weapon.name}")
        self._event_system.emit(
            GameEvent.WEAPON_SWITCHED,
            weapon=new_weapon,
            weapon_name=new_weapon.name
        )
        return new_weapon
    
    def add_weapon(self, weapon_type: WeaponType) -> Optional[WeaponType]:
        """
        Add a new weapon to inventory.
        Replaces current weapon if inventory is full.
        
        Args:
            weapon_type: The weapon to add
            
        Returns:
            The weapon that was replaced, or None
        """
        replaced = None
        
        if weapon_type in self.weapons:
            # Already owned, just switch to it
            self.current_weapon_index = self.weapons.index(weapon_type)
            logger.debug(f"Weapon already owned, switched to: {weapon_type.name}")
        elif len(self.weapons) >= PLAYER_MAX_WEAPONS:
            # Replace current weapon
            replaced = self.weapons[self.current_weapon_index]
            self.weapons[self.current_weapon_index] = weapon_type
            logger.info(f"Weapon replaced: {replaced.name} → {weapon_type.name}")
        else:
            # Add new weapon
            self.weapons.append(weapon_type)
            self.current_weapon_index = len(self.weapons) - 1
            logger.info(f"Weapon added: {weapon_type.name}")
        
        self._event_system.emit(
            GameEvent.WEAPON_PICKED_UP,
            weapon=weapon_type,
            replaced=replaced
        )
        return replaced
    
    def get_current_weapon(self) -> WeaponType:
        """Get the currently equipped weapon type."""
        if not self.weapons:
            return WeaponType.DEFAULT
        return self.weapons[self.current_weapon_index]
    
    def activate_bomb(self) -> bool:
        """
        Activate a screen-clearing bomb.
        
        Returns:
            True if bomb was available and activated
        """
        if self.bombs <= 0:
            logger.debug("No bombs available")
            return False
        
        self.bombs -= 1
        logger.info(f"Bomb activated! {self.bombs} remaining")
        self._event_system.emit(
            GameEvent.BOMB_ACTIVATED,
            bombs_remaining=self.bombs
        )
        return True
    
    # ==================== ANIMATION ====================
    
    def update_animation(self, delta_time: float) -> None:
        """
        Advance animation frame based on timer.
        
        Args:
            delta_time: Time since last frame
        """
        self.animation_timer += delta_time
        
        frame_data = SPRITE_FRAME_DATA.get(f"player_{self.animation_name}", {})
        fps = frame_data.get("fps", self.animation_fps)
        total_frames = frame_data.get("frames", 4)
        
        frame_duration = 1.0 / fps
        
        if self.animation_timer >= frame_duration:
            self.animation_timer -= frame_duration
            self.animation_frame = (self.animation_frame + 1) % total_frames
    
    # ==================== UPDATE ====================
    
    def update(self, delta_time: float) -> None:
        """
        Update player state each frame.
        
        Args:
            delta_time: Time since last frame in seconds
        """
        # Update invincibility timer
        if self.is_invincible:
            self.invincible_timer -= delta_time
            if self.invincible_timer <= 0:
                self.is_invincible = False
                logger.debug("Invincibility ended")
        
        # Update parasite bug timer
        self.update_bug_timer(delta_time)
        
        # Update animation
        self.update_animation(delta_time)
        
        # Death animation completion
        if self.state == PlayerState.DEAD:
            death_frames = SPRITE_FRAME_DATA.get("player_death", {}).get("frames", 6)
            death_fps = SPRITE_FRAME_DATA.get("player_death", {}).get("fps", 10)
            death_duration = death_frames / death_fps
            if self.animation_timer >= death_duration:
                # Death animation complete - trigger respawn logic outside
                pass
    
    # ==================== UTILITY ====================
    
    def get_position(self) -> Tuple[float, float]:
        """Get current player position (top-left corner)."""
        return (self.x, self.y)
    
    def get_center(self) -> Tuple[float, float]:
        """Get player center position (for bullet spawn)."""
        return (self.x + self.width / 2, self.y + self.height / 2)
    
    def get_hitbox(self) -> Tuple[float, float, float, float]:
        """
        Get the collision hitbox.
        
        Returns:
            (x, y, width, height) of hitbox
        """
        hx = self.x + (self.width - self.hitbox_width) / 2
        hy = self.y + (self.height - self.hitbox_height)
        return (hx, hy, self.hitbox_width, self.hitbox_height)
    
    def get_sprite_key(self) -> str:
        """Get the current sprite key for rendering."""
        return f"player_{self.animation_name}"
    
    def is_alive(self) -> bool:
        """Check if player is alive."""
        return self.state not in [PlayerState.DEAD, PlayerState.TRANSFORMED]
    
    def is_playing_death_animation(self) -> bool:
        """Check if currently playing death animation."""
        return self.state == PlayerState.DEAD
    
    def is_death_animation_complete(self) -> bool:
        """Check if death animation has finished playing."""
        if self.state != PlayerState.DEAD:
            return False
        death_data = SPRITE_FRAME_DATA.get("player_death", {})
        total_duration = death_data.get("frames", 6) / death_data.get("fps", 10)
        return self.animation_timer >= total_duration
    
    def to_dict(self) -> dict:
        """Serialize player state for API/network/save."""
        return {
            "x": round(self.x, 2),
            "y": round(self.y, 2),
            "vx": round(self.vx, 2),
            "vy": round(self.vy, 2),
            "health": self.health,
            "lives": self.lives,
            "infection": round(self.infection, 1),
            "infection_stage": self.infection_stage.name,
            "state": self.state.name,
            "facing": self.facing.name,
            "is_grounded": self.is_grounded,
            "is_invincible": self.is_invincible,
            "has_barrier": self.has_barrier,
            "bombs": self.bombs,
            "current_weapon": self.get_current_weapon().name,
            "weapons": [w.name for w in self.weapons],
            "animation": self.animation_name,
            "animation_frame": self.animation_frame,
        }