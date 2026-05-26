"""
Enemies module for CONTRA: HỒNG THỦY KÝ SINH.
Exports all enemy classes and utilities.
"""

from backend.enemies.enemy_base import EnemyBase, EnemyState
from backend.enemies.enemy_data import EnemyData, EnemyDatabase
from backend.enemies.enemy_soldier import EnemySoldier
from backend.enemies.enemy_spider_bot import EnemySpiderBot
from backend.enemies.enemy_whisperer import EnemyWhisperer
from backend.enemies.enemy_zombie import EnemyZombie
from backend.enemies.enemy_parasite_bug import EnemyParasiteBug
from backend.enemies.enemy_spawner import EnemySpawner

__all__ = [
    "EnemyBase",
    "EnemyState",
    "EnemyData",
    "EnemyDatabase",
    "EnemySoldier",
    "EnemySpiderBot",
    "EnemyWhisperer",
    "EnemyZombie",
    "EnemyParasiteBug",
    "EnemySpawner",
]