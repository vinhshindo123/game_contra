"""
Stages module for CONTRA: HỒNG THỦY KÝ SINH.
Exports all stage classes, data, and the stage manager.
"""

from backend.stages.stage_base import StageBase, StageData, SpawnPoint, ItemLocation
from backend.stages.stage1_city import Stage1City
from backend.stages.stage2_lab import Stage2Lab
from backend.stages.stage3_swamp import Stage3Swamp
from backend.stages.stage4_factory import Stage4Factory
from backend.stages.stage5_hive import Stage5Hive
from backend.stages.stage_manager import StageManager

__all__ = [
    # Base
    "StageBase",
    "StageData",
    "SpawnPoint",
    "ItemLocation",
    
    # Stages
    "Stage1City",
    "Stage2Lab",
    "Stage3Swamp",
    "Stage4Factory",
    "Stage5Hive",
    
    # Manager
    "StageManager",
]