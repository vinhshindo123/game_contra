"""
Laser Weapon (L) for CONTRA: HỒNG THỦY KÝ SINH.
Fires a piercing laser beam. Increases infection with each shot.
"""

from typing import List
import logging

from backend.config import (
    WeaponType,
    WEAPON_DAMAGE,
    WEAPON_FIRE_RATE,
    WEAPON_BULLET_SPEED,
    WEAPON_INFECTION_COST,
)
from backend.weapons.weapon_base import WeaponBase, BulletData

logger = logging.getLogger(__name__)


class LaserWeapon(WeaponBase):
    """
    Laser - Piercing energy beam that passes through enemies.
    
    Stats:
    - Damage: 3 (high)
    - Fire Rate: 5 shots/second
    - Bullet Speed: 20 px/frame (very fast, nearly instant)
    - Bullet Count: 1
    - Special: Pierces enemies (has_pierced=True doesn't destroy it)
    - Ammo: Infinite
    - Infection Cost: 0.5 per shot (WARNING: increases infection!)
    """
    
    def __init__(self) -> None:
        super().__init__(
            weapon_type=WeaponType.LASER,
            damage=WEAPON_DAMAGE[WeaponType.LASER],
            fire_rate=WEAPON_FIRE_RATE[WeaponType.LASER],
            bullet_speed=WEAPON_BULLET_SPEED[WeaponType.LASER],
            bullet_count=1,
            spread_angle=0.0,
            ammo=-1,
            bullet_lifetime=0.5,  # Short lifetime = nearly instant
        )
        self.bullet_width = 32  # Wide laser beam
        self.bullet_height = 4
        self.muzzle_offset_x = 35.0
        self.muzzle_offset_y = -5.0
    
    def fire(
        self,
        x: float,
        y: float,
        direction_x: float,
        direction_y: float
    ) -> List[BulletData]:
        """
        Fire a piercing laser beam.
        
        Args:
            x, y: Muzzle position
            direction_x, direction_y: Aim direction
            
        Returns:
            List with one piercing laser BulletData
        """
        vx, vy = self.calculate_velocity(direction_x, direction_y, 0.0)
        
        bullet = self.create_bullet(x, y, vx, vy)
        bullet.width = self.bullet_width
        bullet.height = self.bullet_height
        bullet.has_pierced = False  # Laser CAN pierce, flag starts false
        
        logger.debug("Laser fired! +0.5 infection")
        return [bullet]
    
    def get_infection_cost(self) -> float:
        """
        Laser increases infection with each shot.
        
        Returns:
            0.5 infection per shot
        """
        return WEAPON_INFECTION_COST[WeaponType.LASER]