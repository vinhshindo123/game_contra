"""
Abstract Base Class for all weapons in CONTRA: HỒNG THỦY KÝ SINH.
Defines the interface that every weapon must implement.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Optional, Tuple
import logging
import math

from backend.config import WeaponType

logger = logging.getLogger(__name__)


@dataclass
class BulletData:
    """
    Data for a single bullet instance.
    Used by the renderer and collision system.
    """
    x: float
    y: float
    vx: float
    vy: float
    damage: int = 1
    lifetime: float = 3.0          # Seconds before auto-destroy
    max_lifetime: float = 3.0
    weapon_type: WeaponType = WeaponType.DEFAULT
    owner: str = "player"           # "player" or "enemy"
    width: int = 8
    height: int = 4
    is_active: bool = True
    has_pierced: bool = False       # Laser pierces enemies
    explosion_radius: float = 0.0   # >0 for explosive bullets
    _id: int = field(default=0, repr=False)
    
    # Class-level ID counter
    _id_counter: int = field(default=0, init=False, repr=False)
    
    def __post_init__(self):
        BulletData._id_counter += 1
        self._id = BulletData._id_counter
        self.max_lifetime = self.lifetime
    
    def update(self, delta_time: float) -> None:
        """
        Update bullet position and lifetime.
        
        Args:
            delta_time: Time since last frame in seconds
        """
        if not self.is_active:
            return
        
        # Move
        self.x += self.vx * delta_time * 60
        self.y += self.vy * delta_time * 60
        
        # Reduce lifetime
        self.lifetime -= delta_time
        if self.lifetime <= 0:
            self.is_active = False
    
    def get_position(self) -> Tuple[float, float]:
        """Get current bullet position."""
        return (self.x, self.y)
    
    def get_lifetime_percentage(self) -> float:
        """
        Get remaining lifetime as percentage (1.0 = full, 0.0 = expired).
        Used for fade-out effects.
        """
        return max(0.0, self.lifetime / self.max_lifetime)
    
    def reset(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        damage: int = 1,
        lifetime: float = 3.0,
        weapon_type: WeaponType = WeaponType.DEFAULT,
        owner: str = "player"
    ) -> None:
        """
        Reset bullet for reuse (object pooling).
        
        Args:
            x, y: New position
            vx, vy: New velocity
            damage: New damage value
            lifetime: New lifetime
            weapon_type: New weapon type
            owner: "player" or "enemy"
        """
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.damage = damage
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.weapon_type = weapon_type
        self.owner = owner
        self.is_active = True
        self.has_pierced = False
    
    def __repr__(self) -> str:
        return (
            f"Bullet(id={self._id}, pos=({self.x:.1f},{self.y:.1f}), "
            f"active={self.is_active}, lifetime={self.lifetime:.2f})"
        )


class WeaponBase(ABC):
    """
    Abstract base class for all weapons.
    
    Attributes:
        weapon_type: Enum identifying the weapon
        damage: Base damage per bullet
        fire_rate: Shots per second
        bullet_speed: Pixels per frame at 60fps
        bullet_count: Number of bullets per shot (1 for most weapons)
        spread_angle: Degrees of spread for multi-bullet weapons
        ammo: Current ammo count (-1 for infinite)
        cooldown_time: Seconds between shots
        _fire_timer: Internal cooldown tracker
        bullet_lifetime: How long bullets last
    """
    
    def __init__(
        self,
        weapon_type: WeaponType,
        damage: int,
        fire_rate: float,
        bullet_speed: float,
        bullet_count: int = 1,
        spread_angle: float = 0.0,
        ammo: int = -1,
        bullet_lifetime: float = 3.0,
    ) -> None:
        """
        Initialize a weapon.
        
        Args:
            weapon_type: Weapon identifier
            damage: Damage per bullet
            fire_rate: Shots per second
            bullet_speed: Bullet velocity in pixels/frame
            bullet_count: Bullets per shot
            spread_angle: Spread between bullets in degrees
            ammo: Starting ammo (-1 = infinite)
            bullet_lifetime: How long bullets live
        """
        self.weapon_type: WeaponType = weapon_type
        self.damage: int = damage
        self.fire_rate: float = fire_rate
        self.bullet_speed: float = bullet_speed
        self.bullet_count: int = bullet_count
        self.spread_angle: float = spread_angle
        self.ammo: int = ammo
        self.bullet_lifetime: float = bullet_lifetime
        
        # Cooldown management
        self.cooldown_time: float = 1.0 / fire_rate
        self._fire_timer: float = 0.0
        
        # Bullet dimensions
        self.bullet_width: int = 8
        self.bullet_height: int = 4
        
        # Muzzle flash offset from player center
        self.muzzle_offset_x: float = 30.0
        self.muzzle_offset_y: float = -5.0
        
        logger.debug(f"Weapon created: {weapon_type.name} (dmg={damage}, rate={fire_rate}/s)")
    
    @abstractmethod
    def fire(
        self,
        x: float,
        y: float,
        direction_x: float,
        direction_y: float
    ) -> List[BulletData]:
        """
        Fire the weapon, returning list of bullets created.
        
        Args:
            x: Muzzle X position (world coordinates)
            y: Muzzle Y position (world coordinates)
            direction_x: Aim direction X (-1 to 1, normalized)
            direction_y: Aim direction Y (-1 to 1, normalized)
            
        Returns:
            List of BulletData objects for the fired bullets
        """
        pass
    
    def create_bullet(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        damage: Optional[int] = None
    ) -> BulletData:
        """
        Create a single bullet with this weapon's properties.
        
        Args:
            x, y: Spawn position
            vx, vy: Velocity
            damage: Override damage (uses self.damage if None)
            
        Returns:
            New BulletData instance
        """
        return BulletData(
            x=x,
            y=y,
            vx=vx,
            vy=vy,
            damage=damage if damage is not None else self.damage,
            lifetime=self.bullet_lifetime,
            weapon_type=self.weapon_type,
            owner="player"
        )
    
    def calculate_velocity(
        self,
        direction_x: float,
        direction_y: float,
        angle_offset_degrees: float = 0.0
    ) -> Tuple[float, float]:
        """
        Calculate bullet velocity from direction and optional angle offset.
        
        Args:
            direction_x: Base direction X (-1 to 1)
            direction_y: Base direction Y (-1 to 1)
            angle_offset_degrees: Offset angle in degrees
            
        Returns:
            (vx, vy) tuple
        """
        # Normalize base direction
        length = math.sqrt(direction_x**2 + direction_y**2)
        if length == 0:
            direction_x, direction_y = 1.0, 0.0
            length = 1.0
        
        base_x = direction_x / length
        base_y = direction_y / length
        
        # Calculate base angle
        base_angle = math.atan2(base_y, base_x)
        
        # Apply offset
        final_angle = base_angle + math.radians(angle_offset_degrees)
        
        # Calculate velocity
        vx = math.cos(final_angle) * self.bullet_speed
        vy = math.sin(final_angle) * self.bullet_speed
        
        return (vx, vy)
    
    def can_fire(self, delta_time: float) -> bool:
        """
        Check if weapon can fire (cooldown and ammo check).
        
        Args:
            delta_time: Time since last frame
            
        Returns:
            True if weapon is ready to fire
        """
        self._fire_timer -= delta_time
        
        if self._fire_timer <= 0:
            # Check ammo
            if self.ammo == 0:
                return False
            
            # Reset cooldown
            self._fire_timer = self.cooldown_time
            
            # Consume ammo
            if self.ammo > 0:
                self.ammo -= 1
            
            return True
        
        return False
    
    def reset_cooldown(self) -> None:
        """Reset the fire timer (called when switching weapons)."""
        self._fire_timer = 0.0
    
    def get_cooldown_percentage(self) -> float:
        """
        Get cooldown progress (0.0 = ready, 1.0 = just fired).
        Used for UI cooldown indicator.
        """
        if self._fire_timer <= 0:
            return 0.0
        return self._fire_timer / self.cooldown_time
    
    def get_muzzle_offset(self, facing_right: bool) -> Tuple[float, float]:
        """
        Get the muzzle position offset from player center.
        
        Args:
            facing_right: True if player facing right
            
        Returns:
            (offset_x, offset_y) relative to player center
        """
        if facing_right:
            return (self.muzzle_offset_x, self.muzzle_offset_y)
        else:
            return (-self.muzzle_offset_x, self.muzzle_offset_y)
    
    def get_infection_cost(self) -> float:
        """
        Get how much infection this weapon causes per shot.
        Override in subclasses that increase infection.
        
        Returns:
            Infection increase per shot (0.0 for normal weapons)
        """
        return 0.0
    
    def has_ammo(self) -> bool:
        """Check if weapon has ammo remaining."""
        return self.ammo != 0  # -1 = infinite, >0 = has ammo
    
    def get_ammo_display(self) -> str:
        """Get ammo count for display."""
        if self.ammo == -1:
            return "∞"
        return str(self.ammo)
    
    def reload(self, amount: int = 10) -> None:
        """
        Add ammo to the weapon.
        
        Args:
            amount: Ammo to add
        """
        if self.ammo > 0:
            self.ammo += amount
            logger.debug(f"Reloaded {self.weapon_type.name}: +{amount} ammo → {self.ammo}")
    
    def __repr__(self) -> str:
        return (
            f"Weapon(type={self.weapon_type.name}, "
            f"dmg={self.damage}, rate={self.fire_rate}/s, "
            f"ammo={self.get_ammo_display()})"
        )