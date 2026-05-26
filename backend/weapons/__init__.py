"""
Weapons module for CONTRA: HỒNG THỦY KÝ SINH.
Exports all weapon classes and utilities.
"""

from backend.weapons.weapon_base import WeaponBase, BulletData
from backend.weapons.weapon_data import WeaponData, WeaponDatabase
from backend.weapons.weapon_factory import WeaponFactory
from backend.weapons.bullet import BulletManager
from backend.weapons.weapon_machine_gun import MachineGun
from backend.weapons.weapon_spread import SpreadShot
from backend.weapons.weapon_laser import LaserWeapon
from backend.weapons.weapon_flame import FlameThrower
from backend.weapons.weapon_bomb import BombLauncher

__all__ = [
    "WeaponBase",
    "BulletData",
    "WeaponData",
    "WeaponDatabase",
    "WeaponFactory",
    "BulletManager",
    "MachineGun",
    "SpreadShot",
    "LaserWeapon",
    "FlameThrower",
    "BombLauncher",
]