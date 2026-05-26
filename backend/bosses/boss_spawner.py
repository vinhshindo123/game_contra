"""
Boss spawner for stage bosses.
"""

from typing import Optional

from backend.config import EnemyType, StageID
from backend.bosses.boss1_infected_heli import Boss1InfectedHeli
from backend.bosses.boss2_swamp_monster import Boss2SwampMonster
from backend.bosses.boss3_factory_overlord import Boss3FactoryOverlord
from backend.bosses.boss4_hive_queen import Boss4HiveQueen
from backend.bosses.boss5_final_parasite import Boss5FinalParasite
from backend.bosses.boss_base import BossBase


class BossSpawner:
    def __init__(self) -> None:
        self._current_boss: Optional[BossBase] = None

    def spawn_boss_for_stage(self, stage_id: StageID, x: float, y: float) -> Optional[BossBase]:
        """Spawn the appropriate boss for the given stage."""
        if self._current_boss and self._current_boss.is_alive:
            return None  # Boss already active

        if stage_id == StageID.CITY:
            self._current_boss = Boss1InfectedHeli(x, y)
        elif stage_id == StageID.SWAMP:
            self._current_boss = Boss2SwampMonster(x, y)
        elif stage_id == StageID.FACTORY:
            self._current_boss = Boss3FactoryOverlord(x, y)
        elif stage_id == StageID.HIVE:
            self._current_boss = Boss4HiveQueen(x, y)
        elif stage_id == StageID.LAB:
            self._current_boss = Boss5FinalParasite(x, y)
        else:
            return None

        return self._current_boss

    def get_current_boss(self) -> Optional[BossBase]:
        return self._current_boss

    def clear_boss(self) -> None:
        self._current_boss = None

    def update(self, dt: float) -> None:
        if self._current_boss and self._current_boss.is_alive:
            self._current_boss.update(dt)
        elif self._current_boss and not self._current_boss.is_alive:
            self.clear_boss()
