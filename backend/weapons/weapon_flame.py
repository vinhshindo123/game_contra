"""
Flame Thrower (F) for CONTRA: HỒNG THỦY KÝ SINH.
Fires slow-moving fireballs that explode on impact.
"""

from typing import List
import logging

from backend.config import WeaponType, WEAPON_DAMAGE, WEAPON_FIRE_RATE, WEAPON_BULLET_SPEED
from backend.weapons.weapon_base import WeaponBase, BulletData

logger = logging.getLogger(__name__)


class FlameThrower(WeaponBase):
    """
    Flame Thrower - Slow fireballs with explosion radius.
    
    Stats:
    - Damage: 2 per fireball
    - Fire Rate: 6 shots/second
    - Bullet Speed: 5 px/frame (slow)
    - Bullet Count: 1
    - Special: Explosion radius 30px on impact
    - Ammo: Infinite
    - Infection Cost: 0
    """
    
    def __init__(self) -> None:
        super().__init__(
            weapon_type=WeaponType.FLAME,
            damage=WEAPON_DAMAGE[WeaponType.FLAME],
            fire_rate=WEAPON_FIRE_RATE[WeaponType.FLAME],
            bullet_speed=WEAPON_BULLET_SPEED[WeaponType.FLAME],
            bullet_count=1,
            spread_angle=0.0,
            ammo=-1,
            bullet_lifetime=1.5,  # Short range due to slow speed
        )
        self.bullet_width = 16
        self.bullet_height = 16  # Round fireball
        self.muzzle_offset_x = 28.0
        self.muzzle_offset_y = -3.0
        self.explosion_radius = 30.0  # Pixels
    
    def fire(
        self,
        x: float,
        y: float,
        direction_x: float,
        direction_y: float
    ) -> List[BulletData]:
        """
        Fire a slow-moving fireball with explosion radius.
        
        Args:
            x, y: Muzzle position
            direction_x, direction_y: Aim direction
            
        Returns:
            List with one fireball BulletData
        """
        # Add slight gravitational arc to fireball
        vy_offset = -1.0 if direction_y == 0 else 0  # Slight upward arc
        
        vx, vy = self.calculate_velocity(direction_x, direction_y, 0.0)
        vy += vy_offset
        
        bullet = self.create_bullet(x, y, vx, vy)
        bullet.width = self.bullet_width
        bullet.height = self.bullet_height
        bullet.explosion_radius = self.explosion_radius
        
        logger.debug(f"Fireball launched! explosion_radius={self.explosion_radius}")
        return [bullet]