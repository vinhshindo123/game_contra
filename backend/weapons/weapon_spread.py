"""
Spread Shot (S) for CONTRA: HỒNG THỦY KÝ SINH.
Fires 5 bullets in a 45-degree fan pattern.
"""

from typing import List
import logging

from backend.config import WeaponType, WEAPON_DAMAGE, WEAPON_FIRE_RATE, WEAPON_BULLET_SPEED
from backend.weapons.weapon_base import WeaponBase, BulletData

logger = logging.getLogger(__name__)


class SpreadShot(WeaponBase):
    """
    Spread Shot - 5 bullets in a 45° fan pattern.
    
    Stats:
    - Damage: 1 per bullet
    - Fire Rate: 3 shots/second
    - Bullet Speed: 7 px/frame
    - Bullet Count: 5
    - Spread: 45° total (±22.5° from center)
    - Ammo: Infinite
    - Infection Cost: 0
    """
    
    def __init__(self) -> None:
        super().__init__(
            weapon_type=WeaponType.SPREAD,
            damage=WEAPON_DAMAGE[WeaponType.SPREAD],
            fire_rate=WEAPON_FIRE_RATE[WeaponType.SPREAD],
            bullet_speed=WEAPON_BULLET_SPEED[WeaponType.SPREAD],
            bullet_count=5,
            spread_angle=45.0,  # Total spread
            ammo=-1,
            bullet_lifetime=2.5,
        )
        self.bullet_width = 6
        self.bullet_height = 4
        self.muzzle_offset_x = 30.0
        self.muzzle_offset_y = -5.0
    
    def fire(
        self,
        x: float,
        y: float,
        direction_x: float,
        direction_y: float
    ) -> List[BulletData]:
        """
        Fire 5 bullets in a fan pattern.
        
        Bullet angles: -22.5°, -11.25°, 0°, +11.25°, +22.5°
        
        Args:
            x, y: Muzzle position
            direction_x, direction_y: Center aim direction
            
        Returns:
            List with 5 BulletData
        """
        bullets = []
        
        # Calculate evenly spaced angles
        total_spread = self.spread_angle  # 45°
        bullet_count = self.bullet_count  # 5
        angle_step = total_spread / (bullet_count - 1)  # 11.25°
        start_angle = -total_spread / 2  # -22.5°
        
        for i in range(bullet_count):
            offset_angle = start_angle + (i * angle_step)
            vx, vy = self.calculate_velocity(direction_x, direction_y, offset_angle)
            
            bullet = self.create_bullet(x, y, vx, vy)
            bullet.width = self.bullet_width
            bullet.height = self.bullet_height
            bullets.append(bullet)
        
        logger.debug(f"SpreadShot: {len(bullets)} bullets in {total_spread}° fan")
        return bullets