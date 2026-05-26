"""
Stage 4: Xưởng Máy (Blood Factory) for CONTRA: HỒNG THỦY KÝ SINH.
Industrial slaughterhouse with conveyor belts and crushing machines.
"""

import logging
from typing import List, Dict

from backend.config import StageID, EnemyType
from backend.stages.stage_base import (
    StageBase, StageData, SpawnPoint, ItemLocation
)

logger = logging.getLogger(__name__)


class Stage4Factory(StageBase):
    """
    Stage 4: Xưởng Máy - Lò Sát Sinh Cơ Khí
    
    Background: Blood-stained factory, conveyor belts with body parts,
    crushing machines, welding sparks, workers fused to machines.
    
    Enemies: Soldiers, Spider Bots, Stitched Workers
    Boss: Twin Crushers
    Items: All types (high density)
    
    Length: 7000px (longest stage)
    Checkpoint: x=3500
    
    Special Mechanics:
    - CONVEYOR BELTS: Push player backward/forward
    - CRUSHING PRESSES: Instant-kill if caught under (must time jumps)
    - FLESH DOORS: Require push gesture to open
    - Debris from ceiling (damage if hit)
    - Corpse conveyor (dead bodies on belts, some are still alive!)
    """
    
    def __init__(self) -> None:
        super().__init__()
        
        self.stage_data = StageData(
            stage_id=StageID.FACTORY,
            name="Xưởng Máy - Lò Sát Sinh Cơ Khí",
            background_key="stage4",
            music_key="stage4",
            boss_id=4,
            has_conveyor=True,
            has_crushing=True,
            scroll_speed=1.2,
            stage_length=7000.0,
            ground_y=650.0,
        )
        
        # Conveyor belt zones
        self._conveyor_zones: List[tuple] = [
            (400, 800, 1),      # (x_start, x_end, direction: 1=right, -1=left)
            (1200, 1600, -1),
            (2200, 2600, 1),
            (3200, 3700, -1),
            (4500, 5000, 1),
            (5500, 6000, -1),
        ]
        
        # Crushing press locations
        self._crushing_presses: List[tuple] = [
            (900, 0.5),   # (x, activation_interval_seconds)
            (1800, 0.4),
            (2800, 0.6),
            (4000, 0.5),
            (5200, 0.3),  # Faster near end
            (6200, 0.4),
        ]
        
        # Flesh door locations
        self._flesh_doors: List[float] = [1000, 2100, 3800, 5100]
        
        # Spawn points
        self.spawn_points = [
            # Factory entrance
            SpawnPoint(EnemyType.SOLDIER, x=350, y=610, trigger_x=200,
                      patrol_left=300, patrol_right=400),
            SpawnPoint(EnemyType.SPIDER_BOT, x=600, y=400, trigger_x=400),
            
            # Production line 1
            SpawnPoint(EnemyType.STITCHED_WORKER, x=1000, y=610, trigger_x=800,
                      patrol_left=950, patrol_right=1050),
            SpawnPoint(EnemyType.SOLDIER, x=1400, y=610, trigger_x=1100,
                      patrol_left=1350, patrol_right=1450),
            SpawnPoint(EnemyType.SPIDER_BOT, x=1700, y=350, trigger_x=1500),
            
            # Processing area
            SpawnPoint(EnemyType.STITCHED_WORKER, x=2000, y=610, trigger_x=1800,
                      patrol_left=1950, patrol_right=2050),
            SpawnPoint(EnemyType.SOLDIER, x=2400, y=610, trigger_x=2200,
                      patrol_left=2350, patrol_right=2450),
            SpawnPoint(EnemyType.SPIDER_BOT, x=2700, y=400, trigger_x=2500),
            
            # Checkpoint area
            SpawnPoint(EnemyType.STITCHED_WORKER, x=3100, y=610, trigger_x=2900,
                      patrol_left=3050, patrol_right=3150),
            SpawnPoint(EnemyType.SOLDIER, x=3500, y=610, trigger_x=3300,
                      patrol_left=3450, patrol_right=3550),
            
            # Assembly line
            SpawnPoint(EnemyType.SPIDER_BOT, x=3900, y=350, trigger_x=3700),
            SpawnPoint(EnemyType.STITCHED_WORKER, x=4200, y=610, trigger_x=4000,
                      patrol_left=4150, patrol_right=4250),
            SpawnPoint(EnemyType.SOLDIER, x=4600, y=610, trigger_x=4400,
                      patrol_left=4550, patrol_right=4650),
            SpawnPoint(EnemyType.SPIDER_BOT, x=4900, y=400, trigger_x=4700),
            
            # Pre-boss
            SpawnPoint(EnemyType.STITCHED_WORKER, x=5300, y=610, trigger_x=5100,
                      patrol_left=5250, patrol_right=5350),
            SpawnPoint(EnemyType.SOLDIER, x=5700, y=610, trigger_x=5500,
                      patrol_left=5650, patrol_right=5750),
            SpawnPoint(EnemyType.SPIDER_BOT, x=6000, y=350, trigger_x=5800),
            SpawnPoint(EnemyType.STITCHED_WORKER, x=6400, y=610, trigger_x=6200,
                      patrol_left=6350, patrol_right=6450),
        ]
        
        # Item locations (HIGH DENSITY - factory is generous)
        self.item_locations = [
            ItemLocation("M", x=500, y=560, hidden=False),
            ItemLocation("S", x=1100, y=550, hidden=False),
            ItemLocation("F", x=1600, y=540, hidden=False),
            ItemLocation("M", x=2300, y=560, hidden=False),
            ItemLocation("R", x=2900, y=550, hidden=False),
            ItemLocation("L", x=3300, y=540, hidden=False),
            ItemLocation("M", x=3700, y=560, hidden=False),
            ItemLocation("S", x=4300, y=550, hidden=False),
            ItemLocation("R", x=4800, y=540, hidden=False),
            ItemLocation("F", x=5400, y=560, hidden=False),
            ItemLocation("L", x=5900, y=550, hidden=False),
            ItemLocation("X", x=6500, y=530, hidden=True),   # Hidden Bomb!
            # Cure items slightly more common
            ItemLocation("C", x=1800, y=400, hidden=True),
            ItemLocation("C", x=4400, y=420, hidden=True),
        ]
        
        self.checkpoint_x = 3500.0
        self.boss_trigger_x = 6600.0
        
        logger.info("Stage 4 'Blood Factory' created")
    
    def update(
        self, delta_time: float, player=None, camera_x: float = 0.0
    ) -> None:
        """Update with conveyor and crushing mechanics."""
        super().update(delta_time, player, camera_x)
        
        if not self.is_active or not player:
            return
        
        px = player.x if hasattr(player, 'x') else 0
        
        # Conveyor belt effect
        for belt_start, belt_end, direction in self._conveyor_zones:
            if belt_start <= px <= belt_end:
                if hasattr(player, 'x'):
                    player.x += direction * 2.0 * delta_time * 60
                    logger.debug(
                        f"Stage 4: Conveyor pushing {'right' if direction > 0 else 'left'}"
                    )
                break
        
        # Crushing press danger check
        for press_x, interval in self._crushing_presses:
            if abs(px - press_x) < 40:  # Under the press
                # Press cycle
                import math
                cycle = (camera_x * 0.1) % interval
                if cycle < 0.2:  # Press is slamming (20% of cycle)
                    if hasattr(player, 'take_damage'):
                        player.take_damage("crushing_press")
                        logger.warning("Stage 4: Player caught under crushing press!")
    
    def is_conveyor_zone(self, x: float) -> float:
        """Get conveyor direction at position (0 = no conveyor)."""
        for start, end, direction in self._conveyor_zones:
            if start <= x <= end:
                return direction
        return 0.0
    
    def is_crushing_zone(self, x: float) -> bool:
        """Check if position is under a crushing press."""
        for press_x, _ in self._crushing_presses:
            if abs(x - press_x) < 40:
                return True
        return False
    
    def is_flesh_door(self, x: float) -> bool:
        """Check if there's a flesh door at this position."""
        return x in self._flesh_doors
    
    def load(self) -> None:
        """Load stage 4."""
        logger.info("Loading Stage 4: Blood Factory...")
        self._event_system.emit("MUSIC_CHANGED", track_key=self.stage_data.music_key)
        logger.info("Stage 4 loaded")
    
    def unload(self) -> None:
        """Unload stage 4."""
        logger.info("Unloading Stage 4")
    
    def get_background_layers(self) -> List[Dict]:
        """Get factory background layers."""
        return [
            {
                "path": "backgrounds/stage4_factory.png",
                "scroll_speed": 0.1,
                "y_offset": 0,
                "alpha": 0.5,
                "description": "Factory ceiling and distant machinery"
            },
            {
                "path": "backgrounds/stage4_factory.png",
                "scroll_speed": 0.4,
                "y_offset": 0,
                "alpha": 0.8,
                "description": "Mid-ground conveyor belts and pipes"
            },
            {
                "path": "backgrounds/stage4_factory.png",
                "scroll_speed": 1.0,
                "y_offset": 0,
                "alpha": 1.0,
                "description": "Foreground blood-stained floor"
            },
        ]
    
    def get_environmental_hazards(self) -> List[Dict]:
        """Get factory hazards."""
        return [
            {
                "type": "welding_spark",
                "x": 600,
                "y": 450,
                "width": 20,
                "height": 100,
                "damage": 1,
                "description": "Welding arm sparks"
            },
            {
                "type": "fire_jet",
                "x": 2000,
                "y": 500,
                "width": 30,
                "height": 80,
                "damage": 2,
                "interval": 2.5,
                "description": "Intermittent fire jet"
            },
            {
                "type": "saw_blade",
                "x": 3400,
                "y": 400,
                "width": 40,
                "height": 150,
                "damage": 3,
                "description": "Circular saw blade"
            },
            {
                "type": "fire_jet",
                "x": 5000,
                "y": 480,
                "width": 35,
                "height": 90,
                "damage": 2,
                "interval": 2.0,
                "description": "Plasma cutter"
            },
        ]