"""
Machine Gun (M) for CONTRA: HỒNG THỦY KÝ SINH.
Rapid-fire single bullet weapon. No infection cost.
"""

from typing import List
import logging

from backend.config import WeaponType, WEAPON_DAMAGE, WEAPON_FIRE_RATE, WEAPON_BULLET_SPEED
from backend.weapons.weapon_base import WeaponBase, BulletData

logger = logging.getLogger(__name__)


class MachineGun(WeaponBase):
    """
    Machine Gun - Rapid fire, single bullet, no spread.
    
    Stats:
    - Damage: 1
    - Fire Rate: 8 shots/second
    - Bullet Speed: 10 px/frame
    - Ammo: Infinite
    - Infection Cost: 0
    """
    
    def __init__(self) -> None:
        super().__init__(
            weapon_type=WeaponType.MACHINE_GUN,
            damage=WEAPON_DAMAGE[WeaponType.MACHINE_GUN],
            fire_rate=WEAPON_FIRE_RATE[WeaponType.MACHINE_GUN],
            bullet_speed=WEAPON_BULLET_SPEED[WeaponType.MACHINE_GUN],
            bullet_count=1,
            spread_angle=0.0,
            ammo=-1,  # Infinite ammo
            bullet_lifetime=3.0,
        )
        self.bullet_width = 8
        self.bullet_height = 4
        self.muzzle_offset_x = 32.0
        self.muzzle_offset_y = -5.0
    
    def fire(
        self,
        x: float,
        y: float,
        direction_x: float,
        direction_y: float
    ) -> List[BulletData]:
        """
        Fire a single bullet in the aim direction.
        
        Args:
            x, y: Muzzle position
            direction_x, direction_y: Aim direction
            
        Returns:
            List with one BulletData
        """
        vx, vy = self.calculate_velocity(direction_x, direction_y, 0.0)
        
        bullet = self.create_bullet(x, y, vx, vy)
        bullet.width = self.bullet_width
        bullet.height = self.bullet_height
        
        return [bullet]