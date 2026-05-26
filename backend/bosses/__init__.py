"""
Bosses module for CONTRA: HỒNG THỦY KÝ SINH.
Exports all boss classes, data, and utilities.
"""

from backend.bosses.boss_base import BossBase
from backend.bosses.boss_data import BossData, BossDatabase
from backend.bosses.boss1_infected_heli import Boss1InfectedHelicopter
from backend.bosses.boss2_swamp_monster import Boss2SpiderTank
from backend.bosses.boss3_factory_overlord import Boss3FleshMass
from backend.bosses.boss4_hive_queen import Boss4TwinCrushers
from backend.bosses.boss5_final_parasite import Boss5HiveHeart


# Factory function to create the correct boss for each stage
def create_boss_for_stage(stage_id: int, **kwargs):
    """
    Create the boss instance for a given stage.
    
    Args:
        stage_id: Stage number (1-5)
        **kwargs: Additional arguments passed to boss constructor
        
    Returns:
        BossBase instance for that stage
        
    Raises:
        ValueError: If stage_id is invalid
    """
    boss_classes = {
        1: Boss1InfectedHelicopter,
        2: Boss2SpiderTank,
        3: Boss3FleshMass,
        4: Boss4TwinCrushers,
        5: Boss5HiveHeart,
    }
    
    boss_class = boss_classes.get(stage_id)
    if boss_class is None:
        raise ValueError(f"Invalid stage_id: {stage_id}. Must be 1-5.")
    
    boss = boss_class(**kwargs)
    return boss


__all__ = [
    # Base classes
    "BossBase",
    "BossData",
    "BossDatabase",
    
    # Boss classes
    "Boss1InfectedHelicopter",
    "Boss2SpiderTank",
    "Boss3FleshMass",
    "Boss4TwinCrushers",
    "Boss5HiveHeart",
    
    # Factory
    "create_boss_for_stage",
]