"""
Stage 1: Thành Phố Chạng Vạng (City of Dread) for CONTRA: HỒNG THỦY KÝ SINH.
The opening stage - ruined city streets at night.
"""

import logging
from typing import List, Dict

from backend.config import StageID, EnemyType
from backend.stages.stage_base import (
    StageBase, StageData, SpawnPoint, ItemLocation
)

logger = logging.getLogger(__name__)


class Stage1City(StageBase):
    """
    Stage 1: Thành Phố Chạng Vạng - Đêm Của Xác Sống
    
    Background: Ruined city at night, red sky, purple fungus on buildings,
    flickering street lights, burning cars, corpses on walls.
    
    Enemies: Soldiers (basic), Zombies, Turrets
    Boss: Infected Helicopter
    Items: M, S, B (introductory items)
    
    Length: 5000px (~2 minutes at walking speed)
    Checkpoint: x=2500
    
    Special: Tutorial area at start (first 500px)
    - No enemies for first 200px
    - Popup hints for gesture controls
    - First soldier at x=500 (easy kill)
    """
    
    def __init__(self) -> None:
        super().__init__()
        
        self.stage_data = StageData(
            stage_id=StageID.CITY,
            name="Thành Phố Chạng Vạng - Đêm Của Xác Sống",
            background_key="stage1",
            music_key="stage1",
            boss_id=1,
            scroll_speed=1.0,
            stage_length=5000.0,
            ground_y=600.0,
        )
        
        # Spawn points (tutorial → easy → medium)
        self.spawn_points = [
            # Tutorial zone (x=0-500)
            SpawnPoint(EnemyType.SOLDIER, x=600, y=560, trigger_x=400,
                      patrol_left=500, patrol_right=700),
            
            # Street section 1 (x=500-1500)
            SpawnPoint(EnemyType.SOLDIER, x=850, y=560, trigger_x=700,
                      patrol_left=800, patrol_right=900),
            SpawnPoint(EnemyType.ZOMBIE, x=1000, y=570, trigger_x=800,
                      patrol_left=950, patrol_right=1050),
            SpawnPoint(EnemyType.SOLDIER, x=1200, y=560, trigger_x=1000,
                      patrol_left=1150, patrol_right=1250),
            SpawnPoint(EnemyType.TURRET, x=1350, y=570, trigger_x=1150),
            
            # Street section 2 (x=1500-2500)
            SpawnPoint(EnemyType.ZOMBIE, x=1600, y=570, trigger_x=1400,
                      patrol_left=1550, patrol_right=1650),
            SpawnPoint(EnemyType.SOLDIER, x=1800, y=560, trigger_x=1600,
                      patrol_left=1750, patrol_right=1850),
            SpawnPoint(EnemyType.TURRET, x=2000, y=570, trigger_x=1800),
            SpawnPoint(EnemyType.SOLDIER, x=2200, y=560, trigger_x=2000,
                      patrol_left=2150, patrol_right=2250),
            SpawnPoint(EnemyType.ZOMBIE, x=2400, y=570, trigger_x=2200,
                      patrol_left=2350, patrol_right=2450),
            
            # After checkpoint (x=2500-4000)
            SpawnPoint(EnemyType.SOLDIER, x=2700, y=560, trigger_x=2550,
                      patrol_left=2650, patrol_right=2750),
            SpawnPoint(EnemyType.SOLDIER, x=2900, y=560, trigger_x=2750,
                      patrol_left=2850, patrol_right=2950),
            SpawnPoint(EnemyType.TURRET, x=3100, y=570, trigger_x=2950),
            SpawnPoint(EnemyType.ZOMBIE, x=3300, y=570, trigger_x=3150,
                      patrol_left=3250, patrol_right=3350),
            SpawnPoint(EnemyType.SOLDIER, x=3500, y=560, trigger_x=3350,
                      patrol_left=3450, patrol_right=3550),
            SpawnPoint(EnemyType.TURRET, x=3700, y=570, trigger_x=3550),
            
            # Pre-boss area (x=4000-4500)
            SpawnPoint(EnemyType.SOLDIER, x=4100, y=560, trigger_x=3950,
                      patrol_left=4050, patrol_right=4150),
            SpawnPoint(EnemyType.SOLDIER, x=4300, y=560, trigger_x=4150,
                      patrol_left=4250, patrol_right=4350),
        ]
        
        # Item locations
        self.item_locations = [
            # Tutorial items
            ItemLocation("M", x=550, y=500, hidden=False),   # First Machine Gun
            ItemLocation("B", x=1300, y=480, hidden=False),  # Barrier
            
            # Hidden items (secret areas)
            ItemLocation("S", x=900, y=350, hidden=True),    # Hidden Spread
            ItemLocation("M", x=2100, y=520, hidden=False),  # Extra Machine Gun
            
            # Post-checkpoint items
            ItemLocation("S", x=3000, y=480, hidden=False),  # Spread shot
            ItemLocation("B", x=3800, y=500, hidden=False),  # Barrier before boss
            
            # Extremely rare Cure (hidden)
            ItemLocation("C", x=3200, y=300, hidden=True),   # Hidden Cure!
        ]
        
        # Checkpoint
        self.checkpoint_x = 2500.0
        
        # Boss trigger
        self.boss_trigger_x = 4500.0
        
        logger.info("Stage 1 'City of Dread' created")
    
    def load(self) -> None:
        """Load stage 1 resources."""
        logger.info("Loading Stage 1: City of Dread...")
        # Background music
        self._event_system.emit(
            "MUSIC_CHANGED",
            track_key=self.stage_data.music_key,
            fade_in=1.0
        )
        logger.info("Stage 1 loaded")
    
    def unload(self) -> None:
        """Unload stage 1."""
        logger.info("Unloading Stage 1")
    
    def get_background_layers(self) -> List[Dict]:
        """Get parallax background layers for the city."""
        return [
            {
                "path": "backgrounds/menu_parallax_far.png",
                "scroll_speed": 0.1,
                "y_offset": 0,
                "alpha": 1.0,
                "description": "Red sky with distant buildings"
            },
            {
                "path": "backgrounds/menu_parallax_mid.png",
                "scroll_speed": 0.3,
                "y_offset": 0,
                "alpha": 0.9,
                "description": "Mid-distance ruined buildings"
            },
            {
                "path": "backgrounds/stage1_city.png",
                "scroll_speed": 0.6,
                "y_offset": 0,
                "alpha": 1.0,
                "description": "Near-ground street with cars and corpses"
            },
            {
                "path": "backgrounds/menu_parallax_near.png",
                "scroll_speed": 1.0,
                "y_offset": 0,
                "alpha": 0.7,
                "description": "Foreground debris and fungus"
            },
        ]
    
    def get_environmental_hazards(self) -> List[Dict]:
        """Get stage 1 hazards."""
        return [
            {
                "type": "fire_pit",
                "x": 1700,
                "y": 590,
                "width": 100,
                "height": 30,
                "damage": 1,
                "description": "Burning car wreckage"
            },
            {
                "type": "fire_pit",
                "x": 3400,
                "y": 590,
                "width": 120,
                "height": 30,
                "damage": 1,
                "description": "Fallen helicopter burning"
            },
        ]