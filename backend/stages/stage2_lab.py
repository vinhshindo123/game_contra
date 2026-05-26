"""
Stage 2: Căn Cứ Ngầm (Underground Lab) for CONTRA: HỒNG THỦY KÝ SINH.
Abandoned laboratory with flickering lights and horror elements.
"""

import logging
from typing import List, Dict

from backend.config import StageID, EnemyType
from backend.stages.stage_base import (
    StageBase, StageData, SpawnPoint, ItemLocation
)

logger = logging.getLogger(__name__)


class Stage2Lab(StageBase):
    """
    Stage 2: Căn Cứ Ngầm - Phòng Thí Nghiệm Bỏ Hoang
    
    Background: Dark metal corridors, blood-stained walls,
    broken glass tanks with specimens, flickering fluorescent lights.
    
    Enemies: Soldiers, Spider Bots, Whisperers
    Boss: Spider Tank
    Items: F, L (new weapon introductions)
    
    Length: 5500px
    Checkpoint: x=3000
    
    Special Mechanics:
    - DARKNESS: Lights randomly flicker off for 2-3 seconds
    - Player must use weapon muzzle flash or laser to see
    - Whisperer enemies cause screen distortion
    - Pipes leak steam (visual obstruction)
    """
    
    def __init__(self) -> None:
        super().__init__()
        
        self.stage_data = StageData(
            stage_id=StageID.LAB,
            name="Căn Cứ Ngầm - Phòng Thí Nghiệm Bỏ Hoang",
            background_key="stage2",
            music_key="stage2",
            boss_id=2,
            has_darkness=True,
            scroll_speed=1.1,
            stage_length=5500.0,
            ground_y=620.0,
        )
        
        # Darkness mechanic
        self._darkness_active: bool = False
        self._darkness_timer: float = 0.0
        self._darkness_duration: float = 3.0
        self._darkness_cooldown: float = 8.0
        self._darkness_cooldown_timer: float = 5.0  # First darkness sooner
        
        # Spawn points
        self.spawn_points = [
            # Entrance corridor
            SpawnPoint(EnemyType.SOLDIER, x=500, y=580, trigger_x=300,
                      patrol_left=450, patrol_right=550),
            
            # Lab section 1
            SpawnPoint(EnemyType.SPIDER_BOT, x=800, y=400, trigger_x=600),
            SpawnPoint(EnemyType.SOLDIER, x=1000, y=580, trigger_x=800,
                      patrol_left=950, patrol_right=1050),
            SpawnPoint(EnemyType.WHISPERER, x=1200, y=500, trigger_x=1000),
            
            # Dark corridor
            SpawnPoint(EnemyType.SPIDER_BOT, x=1500, y=350, trigger_x=1300),
            SpawnPoint(EnemyType.SPIDER_BOT, x=1600, y=450, trigger_x=1400),
            SpawnPoint(EnemyType.WHISPERER, x=1800, y=500, trigger_x=1600),
            
            # Specimen room
            SpawnPoint(EnemyType.SOLDIER, x=2100, y=580, trigger_x=1900,
                      patrol_left=2050, patrol_right=2150),
            SpawnPoint(EnemyType.SOLDIER, x=2300, y=580, trigger_x=2100,
                      patrol_left=2250, patrol_right=2350),
            
            # Checkpoint area
            SpawnPoint(EnemyType.SPIDER_BOT, x=2700, y=400, trigger_x=2500),
            SpawnPoint(EnemyType.WHISPERER, x=2900, y=500, trigger_x=2700),
            
            # Post-checkpoint
            SpawnPoint(EnemyType.SOLDIER, x=3300, y=580, trigger_x=3100,
                      patrol_left=3250, patrol_right=3350),
            SpawnPoint(EnemyType.SPIDER_BOT, x=3500, y=350, trigger_x=3300),
            SpawnPoint(EnemyType.WHISPERER, x=3700, y=500, trigger_x=3500),
            
            # Deep lab
            SpawnPoint(EnemyType.SOLDIER, x=4000, y=580, trigger_x=3800,
                      patrol_left=3950, patrol_right=4050),
            SpawnPoint(EnemyType.SPIDER_BOT, x=4200, y=400, trigger_x=4000),
            SpawnPoint(EnemyType.SPIDER_BOT, x=4400, y=300, trigger_x=4200),
            
            # Pre-boss
            SpawnPoint(EnemyType.SOLDIER, x=4700, y=580, trigger_x=4500,
                      patrol_left=4650, patrol_right=4750),
            SpawnPoint(EnemyType.WHISPERER, x=5000, y=500, trigger_x=4800),
        ]
        
        # Item locations
        self.item_locations = [
            ItemLocation("M", x=600, y=540, hidden=False),
            ItemLocation("F", x=1100, y=500, hidden=False),   # First Flame
            ItemLocation("L", x=1700, y=450, hidden=True),    # Hidden Laser
            ItemLocation("B", x=2400, y=540, hidden=False),
            ItemLocation("M", x=3100, y=540, hidden=False),
            ItemLocation("F", x=3600, y=500, hidden=False),
            ItemLocation("L", x=4300, y=480, hidden=False),
            ItemLocation("B", x=4900, y=540, hidden=False),   # Barrier before boss
            ItemLocation("C", x=2800, y=300, hidden=True),    # Hidden Cure (rare!)
        ]
        
        self.checkpoint_x = 3000.0
        self.boss_trigger_x = 5200.0
        
        logger.info("Stage 2 'Underground Lab' created")
    
    def update(
        self, delta_time: float, player=None, camera_x: float = 0.0
    ) -> None:
        """Update with darkness mechanic."""
        super().update(delta_time, player, camera_x)
        
        # Darkness mechanic
        if self.is_active and self.stage_data.has_darkness:
            if self._darkness_active:
                self._darkness_timer -= delta_time
                if self._darkness_timer <= 0:
                    self._darkness_active = False
                    self._darkness_cooldown_timer = self._darkness_cooldown
                    logger.debug("Stage 2: Lights back on")
                    self._event_system.emit("DARKNESS_ENDED")
            else:
                self._darkness_cooldown_timer -= delta_time
                if self._darkness_cooldown_timer <= 0:
                    self._darkness_active = True
                    self._darkness_timer = self._darkness_duration
                    logger.debug("Stage 2: Lights flickered OFF!")
                    self._event_system.emit(
                        "DARKNESS_STARTED",
                        duration=self._darkness_duration
                    )
    
    def load(self) -> None:
        """Load stage 2."""
        logger.info("Loading Stage 2: Underground Lab...")
        self._event_system.emit("MUSIC_CHANGED", track_key=self.stage_data.music_key)
        logger.info("Stage 2 loaded")
    
    def unload(self) -> None:
        """Unload stage 2."""
        self._darkness_active = False
        logger.info("Unloading Stage 2")
    
    def get_background_layers(self) -> List[Dict]:
        """Get lab background layers."""
        return [
            {
                "path": "backgrounds/stage2_lab.png",
                "scroll_speed": 0.2,
                "y_offset": 0,
                "alpha": 0.3,
                "description": "Distant lab corridors"
            },
            {
                "path": "backgrounds/stage2_lab.png",
                "scroll_speed": 0.5,
                "y_offset": 0,
                "alpha": 0.6,
                "description": "Mid-ground lab walls"
            },
            {
                "path": "backgrounds/stage2_lab.png",
                "scroll_speed": 1.0,
                "y_offset": 0,
                "alpha": 1.0,
                "description": "Foreground pipes and tanks"
            },
        ]
    
    def get_environmental_hazards(self) -> List[Dict]:
        """Get lab hazards."""
        return [
            {
                "type": "steam_vent",
                "x": 900,
                "y": 400,
                "width": 30,
                "height": 100,
                "damage": 1,
                "interval": 2.0,
                "description": "Bursting steam pipe"
            },
            {
                "type": "electric_floor",
                "x": 2200,
                "y": 600,
                "width": 200,
                "height": 20,
                "damage": 2,
                "active_interval": 3.0,
                "description": "Electrified floor panel"
            },
            {
                "type": "steam_vent",
                "x": 3800,
                "y": 420,
                "width": 25,
                "height": 100,
                "damage": 1,
                "interval": 1.5,
                "description": "Leaking coolant pipe"
            },
        ]
    
    def is_darkness_active(self) -> bool:
        """Check if darkness is currently active."""
        return self._darkness_active