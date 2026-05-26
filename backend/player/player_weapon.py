"""
Player Weapon Manager for CONTRA: HỒNG THỦY KÝ SINH.
Manages the player's weapon inventory, firing, and ammo.
"""

from typing import Dict, List, Optional
import logging

from backend.config import (
    WeaponType,
    WEAPON_AMMO,
    WEAPON_INFECTION_COST,
    SPRITE_PATHS,
)
from backend.core.event_system import EventSystem, GameEvent
from backend.player.player import Player
from backend.weapons.weapon_base import WeaponBase, BulletData
from backend.weapons.weapon_factory import WeaponFactory

logger = logging.getLogger(__name__)


class PlayerWeapon:
    """
    Manages weapon inventory and firing for the player.
    
    Handles:
    - Weapon switching (max 2 weapons)
    - Weapon pickup and replacement
    - Firing with infection cost
    - Rapid fire modifier
    - Ammo tracking
    """
    
    def __init__(self, player: Player) -> None:
        """
        Initialize weapon manager.
        
        Args:
            player: The Player instance
        """
        self.player = player
        self._events = EventSystem()
        self._factory = WeaponFactory()
        
        # Active weapon instances
        self._weapons: Dict[WeaponType, WeaponBase] = {}
        
        # Rapid fire modifier
        self._has_rapid_fire: bool = False
        
        # Bullet management
        self._active_bullets: List[BulletData] = []
        
        logger.info("PlayerWeapon initialized")
    
    # ==================== WEAPON MANAGEMENT ====================
    
    def add_weapon(self, weapon_type: WeaponType) -> Optional[WeaponType]:
        """
        Add a weapon to inventory. Replaces current if full.
        
        Args:
            weapon_type: Weapon to add
            
        Returns:
            The replaced weapon type, or None
        """
        if weapon_type == WeaponType.RAPID_FIRE:
            self._has_rapid_fire = True
            logger.info("Rapid Fire modifier acquired!")
            return None
        
        # Ensure weapon instance exists
        if weapon_type not in self._weapons:
            self._weapons[weapon_type] = self._factory.create_weapon(weapon_type)
        
        replaced = self.player.add_weapon(weapon_type)
        
        if replaced and replaced != WeaponType.DEFAULT:
            # Remove replaced weapon from cache
            if replaced in self._weapons and replaced not in self.player.weapons:
                del self._weapons[replaced]
        
        return replaced
    
    def switch_weapon(self) -> Optional[WeaponType]:
        """Switch to next weapon. Returns new weapon type."""
        old_weapon = self.player.get_current_weapon()
        new_weapon = self.player.switch_weapon()
        
        if new_weapon:
            # Reset cooldown on switch
            if new_weapon in self._weapons:
                self._weapons[new_weapon].reset_cooldown()
        
        return new_weapon
    
    def get_current_weapon(self) -> WeaponBase:
        """Get the currently equipped weapon instance."""
        weapon_type = self.player.get_current_weapon()
        
        if weapon_type not in self._weapons:
            self._weapons[weapon_type] = self._factory.create_weapon(weapon_type)
        
        return self._weapons[weapon_type]
    
    # ==================== FIRING ====================
    
    def fire(
        self,
        aim_x: float,
        aim_y: float,
        delta_time: float
    ) -> List[BulletData]:
        """
        Attempt to fire the current weapon.
        
        Args:
            aim_x: Aim direction X (-1 to 1)
            aim_y: Aim direction Y (-1 to 1)
            delta_time: Time since last frame
            
        Returns:
            List of BulletData for spawned bullets
        """
        weapon = self.get_current_weapon()
        weapon_type = self.player.get_current_weapon()
        
        # Check if can fire
        if not weapon.can_fire(delta_time):
            return []
        
        # Check ammo
        ammo = WEAPON_AMMO.get(weapon_type, -1)
        if ammo == 0:
            logger.debug(f"Weapon out of ammo: {weapon_type.name}")
            return []
        
        # Get bullet spawn position
        center_x, center_y = self.player.get_center()
        muzzle_offset_x, muzzle_offset_y = weapon.get_muzzle_offset(
            self.player.facing.name == "RIGHT"
        )
        
        # Flip aim if facing left
        if self.player.facing.name == "LEFT":
            aim_x = -abs(aim_x)
        
        spawn_x = center_x + muzzle_offset_x
        spawn_y = center_y + muzzle_offset_y
        
        # Fire!
        bullets = weapon.fire(spawn_x, spawn_y, aim_x, aim_y)
        
        # Apply rapid fire (spawn extra bullets)
        if self._has_rapid_fire and bullets:
            # Reduce damage per bullet but fire twice
            for bullet in bullets:
                bullet.damage = max(1, bullet.damage // 2)
            extra_bullets = weapon.fire(spawn_x, spawn_y, aim_x, aim_y)
            for bullet in extra_bullets:
                bullet.damage = max(1, bullet.damage // 2)
            bullets.extend(extra_bullets)
        
        # Apply infection cost
        infection_cost = WEAPON_INFECTION_COST.get(weapon_type, 0.0)
        if infection_cost > 0:
            self.player.add_infection(infection_cost, f"weapon_{weapon_type.name}")
        
        # Track bullets
        self._active_bullets.extend(bullets)
        
        # Emit event
        self._events.emit(
            GameEvent.WEAPON_FIRED,
            weapon=weapon_type.name,
            bullet_count=len(bullets),
            position=(spawn_x, spawn_y),
            direction=(aim_x, aim_y)
        )
        
        logger.debug(
            f"Fired {weapon_type.name}: {len(bullets)} bullets "
            f"at angle ({aim_x:.2f}, {aim_y:.2f})"
        )
        
        return bullets
    
    def can_fire(self, delta_time: float) -> bool:
        """Check if the current weapon can fire."""
        weapon = self.get_current_weapon()
        return weapon.can_fire(delta_time)
    
    # ==================== SPECIAL ====================
    
    def activate_bomb(self) -> bool:
        """
        Activate a screen-clearing bomb.
        
        Returns:
            True if bomb was activated
        """
        return self.player.activate_bomb()
    
    def get_bomb_count(self) -> int:
        """Get remaining bombs."""
        return self.player.bombs
    
    def add_bomb(self) -> None:
        """Add a bomb to inventory."""
        self.player.bombs += 1
        logger.info(f"Bomb acquired! Total: {self.player.bombs}")
    
    # ==================== BARRIER ====================
    
    def has_barrier(self) -> bool:
        """Check if barrier shield is active."""
        return self.player.has_barrier
    
    def activate_barrier(self) -> None:
        """Activate barrier shield."""
        self.player.has_barrier = True
        logger.info("Barrier shield activated!")
    
    # ==================== RAPID FIRE ====================
    
    def has_rapid_fire(self) -> bool:
        """Check if Rapid Fire modifier is active."""
        return self._has_rapid_fire
    
    # ==================== CLEANUP ====================
    
    def cleanup_expired_bullets(self) -> None:
        """Remove expired bullets from tracking."""
        self._active_bullets = [
            b for b in self._active_bullets if b.lifetime > 0
        ]
    
    def get_active_bullets(self) -> List[BulletData]:
        """Get all active bullets."""
        return self._active_bullets
    
    # ==================== RESET ====================
    
    def reset(self) -> None:
        """Reset weapon manager (on death, new game)."""
        self._weapons.clear()
        self._active_bullets.clear()
        self._has_rapid_fire = False
        logger.debug("PlayerWeapon reset")
    
    def to_dict(self) -> dict:
        """Serialize weapon state."""
        return {
            "current_weapon": self.player.get_current_weapon().name,
            "weapons": [w.name for w in self.player.weapons],
            "has_barrier": self.player.has_barrier,
            "bombs": self.player.bombs,
            "has_rapid_fire": self._has_rapid_fire,
            "active_bullets": len(self._active_bullets),
        }