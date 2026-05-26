"""
Weapon Data for CONTRA: HỒNG THỦY KÝ SINH.
Centralized weapon stats and configuration.
"""

from dataclasses import dataclass
from typing import Dict

from backend.config import (
    WeaponType,
    WEAPON_DAMAGE,
    WEAPON_FIRE_RATE,
    WEAPON_BULLET_SPEED,
    WEAPON_INFECTION_COST,
    WEAPON_AMMO,
    WEAPON_SYMBOLS,
)


@dataclass
class WeaponData:
    """Configuration data for a single weapon type."""
    weapon_type: WeaponType
    symbol: str               # Display letter (M, S, L, F, X, R)
    name: str                 # Display name
    damage: int               # Damage per bullet
    fire_rate: float          # Shots per second
    bullet_speed: float       # Pixels per frame
    bullet_count: int         # Bullets per shot
    spread_angle: float       # Degrees spread for multi-bullet
    ammo: int                 # Starting ammo (-1 = infinite)
    bullet_lifetime: float    # Seconds
    infection_cost: float     # Infection increase per shot
    description: str          # Flavor text


class WeaponDatabase:
    """
    Central database of all weapon configurations.
    Use get_weapon_data() to retrieve stats for any weapon type.
    """
    
    _weapons: Dict[WeaponType, WeaponData] = {
        WeaponType.DEFAULT: WeaponData(
            weapon_type=WeaponType.DEFAULT,
            symbol="",
            name="Súng Thường",
            damage=WEAPON_DAMAGE[WeaponType.DEFAULT],
            fire_rate=WEAPON_FIRE_RATE[WeaponType.DEFAULT],
            bullet_speed=WEAPON_BULLET_SPEED[WeaponType.DEFAULT],
            bullet_count=1,
            spread_angle=0.0,
            ammo=WEAPON_AMMO[WeaponType.DEFAULT],
            bullet_lifetime=3.0,
            infection_cost=WEAPON_INFECTION_COST[WeaponType.DEFAULT],
            description="Súng tiêu chuẩn của chiến binh. Bắn chậm, sát thương thấp."
        ),
        WeaponType.MACHINE_GUN: WeaponData(
            weapon_type=WeaponType.MACHINE_GUN,
            symbol="M",
            name="Súng Máy",
            damage=WEAPON_DAMAGE[WeaponType.MACHINE_GUN],
            fire_rate=WEAPON_FIRE_RATE[WeaponType.MACHINE_GUN],
            bullet_speed=WEAPON_BULLET_SPEED[WeaponType.MACHINE_GUN],
            bullet_count=1,
            spread_angle=0.0,
            ammo=WEAPON_AMMO[WeaponType.MACHINE_GUN],
            bullet_lifetime=3.0,
            infection_cost=WEAPON_INFECTION_COST[WeaponType.MACHINE_GUN],
            description="Bắn nhanh gấp đôi súng thường. Liên thanh hủy diệt!"
        ),
        WeaponType.SPREAD: WeaponData(
            weapon_type=WeaponType.SPREAD,
            symbol="S",
            name="Đạn Tỏa",
            damage=WEAPON_DAMAGE[WeaponType.SPREAD],
            fire_rate=WEAPON_FIRE_RATE[WeaponType.SPREAD],
            bullet_speed=WEAPON_BULLET_SPEED[WeaponType.SPREAD],
            bullet_count=5,
            spread_angle=11.25,  # 45° total / 4 gaps = 11.25° between bullets
            ammo=WEAPON_AMMO[WeaponType.SPREAD],
            bullet_lifetime=2.5,
            infection_cost=WEAPON_INFECTION_COST[WeaponType.SPREAD],
            description="Bắn 5 viên đạn tỏa quạt 45°. Phủ sóng toàn màn hình!"
        ),
        WeaponType.LASER: WeaponData(
            weapon_type=WeaponType.LASER,
            symbol="L",
            name="Laser",
            damage=WEAPON_DAMAGE[WeaponType.LASER],
            fire_rate=WEAPON_FIRE_RATE[WeaponType.LASER],
            bullet_speed=WEAPON_BULLET_SPEED[WeaponType.LASER],
            bullet_count=1,
            spread_angle=0.0,
            ammo=WEAPON_AMMO[WeaponType.LASER],
            bullet_lifetime=0.5,
            infection_cost=WEAPON_INFECTION_COST[WeaponType.LASER],
            description="Tia năng lượng xuyên thấu mọi kẻ địch. CẢNH BÁO: Tăng nhiễm khuẩn nhanh!"
        ),
        WeaponType.FLAME: WeaponData(
            weapon_type=WeaponType.FLAME,
            symbol="F",
            name="Súng Lửa",
            damage=WEAPON_DAMAGE[WeaponType.FLAME],
            fire_rate=WEAPON_FIRE_RATE[WeaponType.FLAME],
            bullet_speed=WEAPON_BULLET_SPEED[WeaponType.FLAME],
            bullet_count=1,
            spread_angle=0.0,
            ammo=WEAPON_AMMO[WeaponType.FLAME],
            bullet_lifetime=1.5,
            infection_cost=WEAPON_INFECTION_COST[WeaponType.FLAME],
            description="Cầu lửa xoáy nổ lan khi chạm đất. Thiêu rụi bọn chúng!"
        ),
        WeaponType.BOMB_LAUNCHER: WeaponData(
            weapon_type=WeaponType.BOMB_LAUNCHER,
            symbol="X",
            name="Súng Phóng Bom",
            damage=WEAPON_DAMAGE[WeaponType.BOMB_LAUNCHER],
            fire_rate=WEAPON_FIRE_RATE[WeaponType.BOMB_LAUNCHER],
            bullet_speed=WEAPON_BULLET_SPEED[WeaponType.BOMB_LAUNCHER],
            bullet_count=1,
            spread_angle=0.0,
            ammo=WEAPON_AMMO[WeaponType.BOMB_LAUNCHER],
            bullet_lifetime=2.0,
            infection_cost=WEAPON_INFECTION_COST[WeaponType.BOMB_LAUNCHER],
            description="Đạn nổ diện rộng sát thương cực mạnh. CẢNH BÁO: Nhiễm khuẩn tối đa!"
        ),
        WeaponType.RAPID_FIRE: WeaponData(
            weapon_type=WeaponType.RAPID_FIRE,
            symbol="R",
            name="Bắn Nhanh",
            damage=0,  # Modifier, not a weapon itself
            fire_rate=0,
            bullet_speed=0,
            bullet_count=1,
            spread_angle=0.0,
            ammo=-1,
            bullet_lifetime=0,
            infection_cost=0.0,
            description="Nhân đôi tốc độ bắn của vũ khí hiện tại!"
        ),
    }
    
    @classmethod
    def get_weapon_data(cls, weapon_type: WeaponType) -> WeaponData:
        """
        Get configuration data for a weapon type.
        
        Args:
            weapon_type: The weapon to get data for
            
        Returns:
            WeaponData with all stats
        """
        return cls._weapons.get(weapon_type, cls._weapons[WeaponType.DEFAULT])
    
    @classmethod
    def get_all_weapons(cls) -> Dict[WeaponType, WeaponData]:
        """Get all weapon configurations."""
        return cls._weapons.copy()
    
    @classmethod
    def get_weapon_by_symbol(cls, symbol: str) -> WeaponType:
        """
        Find weapon type by its power-up symbol.
        
        Args:
            symbol: Item letter (M, S, L, F, X, R)
            
        Returns:
            Corresponding WeaponType
        """
        for wtype, data in cls._weapons.items():
            if data.symbol == symbol:
                return wtype
        return WeaponType.DEFAULT