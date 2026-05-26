"""
Bullet Manager for CONTRA: HỒNG THỦY KÝ SINH.
Manages bullet lifecycle, pooling, and rendering data.
"""

from typing import Callable, List, Optional
import logging

from backend.config import WeaponType
from backend.core.object_pool import ObjectPool
from backend.weapons.weapon_base import BulletData

logger = logging.getLogger(__name__)


class BulletManager:
    """
    Manages all active bullets in the game using object pooling.
    
    Handles:
    - Bullet creation and pooling
    - Bullet updates (position, lifetime)
    - Bullet cleanup (expired bullets)
    - Collision data access
    """
    
    # Singleton
    _instance: Optional["BulletManager"] = None
    
    def __new__(cls) -> "BulletManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self) -> None:
        if self._initialized:
            return
        
        # Create bullet pool
        self._pool: ObjectPool[BulletData] = ObjectPool(
            factory=lambda: BulletData(x=0, y=0, vx=0, vy=0),
            reset_func=lambda b: b.reset(0, 0, 0, 0),
            initial_size=100,
            max_size=500,
            name="BulletPool"
        )
        
        # Active bullets
        self._player_bullets: List[BulletData] = []
        self._enemy_bullets: List[BulletData] = []
        
        # Screen bounds for auto-cleanup
        self._screen_width: int = 1280
        self._screen_height: int = 720
        
        self._initialized = True
        logger.info("BulletManager initialized")
    
    def create_bullet(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        damage: int = 1,
        weapon_type: WeaponType = WeaponType.DEFAULT,
        owner: str = "player",
        lifetime: float = 3.0,
        explosion_radius: float = 0.0,
    ) -> BulletData:
        """
        Create a new bullet from the pool.
        
        Args:
            x, y: Spawn position
            vx, vy: Velocity
            damage: Damage value
            weapon_type: Type of weapon that fired
            owner: "player" or "enemy"
            lifetime: Seconds before auto-destroy
            explosion_radius: >0 for explosive bullets
            
        Returns:
            The created BulletData
        """
        bullet = self._pool.get()
        bullet.reset(x, y, vx, vy, damage, lifetime, weapon_type, owner)
        bullet.explosion_radius = explosion_radius
        
        if owner == "player":
            self._player_bullets.append(bullet)
        else:
            self._enemy_bullets.append(bullet)
        
        logger.debug(f"Bullet spawned: owner={owner}, type={weapon_type.name}")
        return bullet
    
    def create_bullets(self, bullet_data_list: List[BulletData]) -> List[BulletData]:
        """
        Add multiple bullets at once.
        
        Args:
            bullet_data_list: List of BulletData from weapon.fire()
            
        Returns:
            List of bullets added
        """
        result = []
        for bd in bullet_data_list:
            bullet = self.create_bullet(
                x=bd.x, y=bd.y,
                vx=bd.vx, vy=bd.vy,
                damage=bd.damage,
                weapon_type=bd.weapon_type,
                owner=bd.owner,
                lifetime=bd.lifetime,
                explosion_radius=bd.explosion_radius,
            )
            result.append(bullet)
        return result
    
    def release_bullet(self, bullet: BulletData) -> None:
        """
        Return a bullet to the pool.
        
        Args:
            bullet: The bullet to release
        """
        bullet.is_active = False
        
        if bullet in self._player_bullets:
            self._player_bullets.remove(bullet)
        if bullet in self._enemy_bullets:
            self._enemy_bullets.remove(bullet)
        
        self._pool.release(bullet)
    
    def update(self, delta_time: float) -> None:
        """
        Update all active bullets.
        
        Args:
            delta_time: Time since last frame
        """
        # Update player bullets
        for bullet in self._player_bullets[:]:
            bullet.update(delta_time)
            if not bullet.is_active or self._is_off_screen(bullet):
                self.release_bullet(bullet)
        
        # Update enemy bullets
        for bullet in self._enemy_bullets[:]:
            bullet.update(delta_time)
            if not bullet.is_active or self._is_off_screen(bullet):
                self.release_bullet(bullet)
    
    def _is_off_screen(self, bullet: BulletData) -> bool:
        """Check if bullet is outside screen bounds."""
        margin = 50  # Extra margin before cleanup
        return (
            bullet.x < -margin or
            bullet.x > self._screen_width + margin or
            bullet.y < -margin or
            bullet.y > self._screen_height + margin
        )
    
    def get_player_bullets(self) -> List[BulletData]:
        """Get all active player bullets."""
        return [b for b in self._player_bullets if b.is_active]
    
    def get_enemy_bullets(self) -> List[BulletData]:
        """Get all active enemy bullets."""
        return [b for b in self._enemy_bullets if b.is_active]
    
    def get_all_bullets(self) -> List[BulletData]:
        """Get all active bullets."""
        return self.get_player_bullets() + self.get_enemy_bullets()
    
    def clear_all(self) -> None:
        """Clear all bullets (e.g., bomb activated)."""
        for bullet in self._player_bullets[:]:
            self.release_bullet(bullet)
        for bullet in self._enemy_bullets[:]:
            self.release_bullet(bullet)
        logger.info("All bullets cleared")
    
    def get_count(self, owner: Optional[str] = None) -> int:
        """
        Get bullet count by owner.
        
        Args:
            owner: "player", "enemy", or None for all
        """
        if owner == "player":
            return len(self._player_bullets)
        elif owner == "enemy":
            return len(self._enemy_bullets)
        else:
            return len(self._player_bullets) + len(self._enemy_bullets)
    
    def get_stats(self) -> dict:
        """Get pool statistics."""
        stats = self._pool.get_stats()
        stats["player_bullets"] = len(self._player_bullets)
        stats["enemy_bullets"] = len(self._enemy_bullets)
        return stats
    
    def reset(self) -> None:
        """Reset bullet manager (on game restart)."""
        self.clear_all()
        logger.debug("BulletManager reset")