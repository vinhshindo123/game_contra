"""
Bomb Launcher (X) for CONTRA: HỒNG THỦY KÝ SINH.
Fires explosive projectiles with large blast radius. High infection cost.
"""

from typing import List
import logging

from backend.config import (
    WeaponType,
    WEAPON_DAMAGE,
    WEAPON_FIRE_RATE,
    WEAPON_BULLET_SPEED,
    WEAPON_AMMO,
    WEAPON_INFECTION_COST,
)
from backend.weapons.weapon_base import WeaponBase, BulletData

logger = logging.getLogger(__name__)


class BombLauncher(WeaponBase):
    """
    Bomb Launcher - Explosive projectiles with large area damage.
    
    Stats:
    - Damage: 5 (very high)
    - Fire Rate: 1 shot/second (slow)
    - Bullet Speed: 4 px/frame (slow, arcs)
    - Bullet Count: 1
    - Special: Explosion radius 60px (huge!)
    - Ammo: 10 shots (limited!)
    - Infection Cost: 1.0 per shot (VERY DANGEROUS!)
    """
    
    def __init__(self) -> None:
        super().__init__(
            weapon_type=WeaponType.BOMB_LAUNCHER,
            damage=WEAPON_DAMAGE[WeaponType.BOMB_LAUNCHER],
            fire_rate=WEAPON_FIRE_RATE[WeaponType.BOMB_LAUNCHER],
            bullet_speed=WEAPON_BULLET_SPEED[WeaponType.BOMB_LAUNCHER],
            bullet_count=1,
            spread_angle=0.0,
            ammo=WEAPON_AMMO[WeaponType.BOMB_LAUNCHER],
            bullet_lifetime=2.0,
        )
        self.bullet_width = 16
        self.bullet_height = 16
        self.muzzle_offset_x = 25.0
        self.muzzle_offset_y = -5.0
        self.explosion_radius = 60.0  # Large explosion
    
    def fire(
        self,
        x: float,
        y: float,
        direction_x: float,
        direction_y: float
    ) -> List[BulletData]:
        """
        Fire an explosive bomb projectile.
        
        Args:
            x, y: Muzzle position
            direction_x, direction_y: Aim direction
            
        Returns:
            List with one bomb BulletData
        """
        # Bombs have slight upward arc
        vy_offset = -2.0
        
        vx, vy = self.calculate_velocity(direction_x, direction_y, 0.0)
        vy += vy_offset
        
        bullet = self.create_bullet(x, y, vx, vy)
        bullet.width = self.bullet_width
        bullet.height = self.bullet_height
        bullet.explosion_radius = self.explosion_radius
        
        logger.warning(
            f"Bomb launched! dmg={self.damage}, "
            f"radius={self.explosion_radius}, "
            f"ammo={self.ammo}, "
            f"infection=+{self.get_infection_cost()}"
        )
        return [bullet]
    
    def get_infection_cost(self) -> float:
        """
        Bomb Launcher causes heavy infection.
        
        Returns:
            1.0 infection per shot
        """
        return WEAPON_INFECTION_COST[WeaponType.BOMB_LAUNCHER]