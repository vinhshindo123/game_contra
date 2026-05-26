"""
Weapon Factory for CONTRA: HỒNG THỦY KÝ SINH.
Creates and caches weapon instances using Factory Pattern.
"""

from typing import Dict, Optional
import logging

from backend.config import WeaponType
from backend.weapons.weapon_base import WeaponBase
from backend.weapons.weapon_data import WeaponDatabase, WeaponData

logger = logging.getLogger(__name__)


class WeaponFactory:
    """
    Factory for creating Weapon instances.
    Caches weapon instances to reuse them (weapons are stateless except cooldown/ammo).
    
    Usage:
        factory = WeaponFactory()
        machine_gun = factory.create_weapon(WeaponType.MACHINE_GUN)
    """
    
    def __init__(self) -> None:
        self._cache: Dict[WeaponType, WeaponBase] = {}
        logger.info("WeaponFactory initialized")
    
    def create_weapon(self, weapon_type: WeaponType) -> WeaponBase:
        """
        Create or retrieve a cached weapon instance.
        
        Args:
            weapon_type: The weapon type to create
            
        Returns:
            WeaponBase instance ready to use
        """
        # Return cached instance if available
        if weapon_type in self._cache:
            weapon = self._cache[weapon_type]
            weapon.reset_cooldown()  # Reset cooldown on retrieval
            return weapon
        
        # Create new instance based on type
        weapon_data = WeaponDatabase.get_weapon_data(weapon_type)
        
        if weapon_type == WeaponType.MACHINE_GUN:
            weapon = self._create_machine_gun(weapon_data)
        elif weapon_type == WeaponType.SPREAD:
            weapon = self._create_spread(weapon_data)
        elif weapon_type == WeaponType.LASER:
            weapon = self._create_laser(weapon_data)
        elif weapon_type == WeaponType.FLAME:
            weapon = self._create_flame(weapon_data)
        elif weapon_type == WeaponType.BOMB_LAUNCHER:
            weapon = self._create_bomb_launcher(weapon_data)
        else:
            weapon = self._create_default(weapon_data)
        
        # Cache and return
        self._cache[weapon_type] = weapon
        logger.debug(f"Weapon created and cached: {weapon_type.name}")
        return weapon
    
    def _create_default(self, data: WeaponData) -> WeaponBase:
        """Create default weapon."""
        from backend.weapons.weapon_machine_gun import MachineGun
        return MachineGun()
    
    def _create_machine_gun(self, data: WeaponData) -> WeaponBase:
        """Create Machine Gun."""
        from backend.weapons.weapon_machine_gun import MachineGun
        return MachineGun()
    
    def _create_spread(self, data: WeaponData) -> WeaponBase:
        """Create Spread Shot."""
        from backend.weapons.weapon_spread import SpreadShot
        return SpreadShot()
    
    def _create_laser(self, data: WeaponData) -> WeaponBase:
        """Create Laser."""
        from backend.weapons.weapon_laser import LaserWeapon
        return LaserWeapon()
    
    def _create_flame(self, data: WeaponData) -> WeaponBase:
        """Create Flame Thrower."""
        from backend.weapons.weapon_flame import FlameThrower
        return FlameThrower()
    
    def _create_bomb_launcher(self, data: WeaponData) -> WeaponBase:
        """Create Bomb Launcher."""
        from backend.weapons.weapon_bomb import BombLauncher
        return BombLauncher()
    
    def get_cached_weapon(self, weapon_type: WeaponType) -> Optional[WeaponBase]:
        """Get a cached weapon without creating."""
        return self._cache.get(weapon_type)
    
    def clear_cache(self) -> None:
        """Clear the weapon cache."""
        self._cache.clear()
        logger.debug("WeaponFactory cache cleared")
    
    def get_cache_info(self) -> dict:
        """Get cache statistics."""
        return {
            "cached_weapons": len(self._cache),
            "weapon_types": [w.name for w in self._cache.keys()],
        }