"""
Stage 3: Thác Độc Tố (Toxic Swamp) for CONTRA: HỒNG THỦY KÝ SINH.
Toxic swamp with Miasma fog that increases infection.
"""

import logging
from typing import List, Dict

from backend.config import StageID, EnemyType, INFECTION_PER_SECOND_IN_FOG
from backend.stages.stage_base import (
    StageBase, StageData, SpawnPoint, ItemLocation
)

logger = logging.getLogger(__name__)


class Stage3Swamp(StageBase):
    """
    Stage 3: Thác Độc Tố - Đầm Lầy Nấm Mốc
    
    Background: Toxic swamp with white pus waterfall, trees with eyes,
    thick purple Miasma fog, giant mushrooms, bones on ground.
    
    Enemies: Zombies, Parasite Bugs, Snipers
    Boss: Flesh Mass
    Items: R (new), M, S, C
    
    Length: 6000px
    Checkpoint: x=3000
    
    Special Mechanics:
    - MIASMA FOG: Thick fog increases infection by 2%/second!
    - Must find safe bubbles (clean air pockets) to reduce infection
    - Standing in fog too long = dangerous infection buildup
    - Slippery ground (reduced player friction)
    - Parasite bugs constantly spawn from the swamp
    """
    
    def __init__(self) -> None:
        super().__init__()
        
        self.stage_data = StageData(
            stage_id=StageID.SWAMP,
            name="Thác Độc Tố - Đầm Lầy Nấm Mốc",
            background_key="stage3",
            music_key="stage3",
            boss_id=3,
            has_fog=True,
            scroll_speed=0.9,  # Slightly slower due to swamp terrain
            stage_length=6000.0,
            ground_y=580.0,
        )
        
        # Fog zones (x_start, x_end, intensity 0-1)
        self._fog_zones: List[tuple] = [
            (200, 1500, 0.6),    # Light fog
            (1500, 2500, 0.9),   # Dense fog
            (2500, 3500, 0.4),   # Clearing (near checkpoint)
            (3500, 4500, 0.8),   # Dense fog
            (4500, 5500, 1.0),   # MAX fog before boss
        ]
        
        # Safe bubbles (clean air)
        self._safe_bubbles: List[tuple] = [
            (800, 480, 120),     # (x, y, radius)
            (1800, 500, 100),
            (2800, 460, 150),    # Large bubble near checkpoint
            (3200, 490, 100),
            (4200, 470, 120),
        ]
        
        # Spawn points
        self.spawn_points = [
            # Swamp entrance
            SpawnPoint(EnemyType.ZOMBIE, x=400, y=550, trigger_x=200,
                      patrol_left=350, patrol_right=450),
            SpawnPoint(EnemyType.PARASITE_BUG, x=600, y=400, trigger_x=400),
            
            # Dense fog area 1
            SpawnPoint(EnemyType.ZOMBIE, x=900, y=550, trigger_x=700,
                      patrol_left=850, patrol_right=950),
            SpawnPoint(EnemyType.ZOMBIE, x=1100, y=550, trigger_x=900,
                      patrol_left=1050, patrol_right=1150),
            SpawnPoint(EnemyType.PARASITE_BUG, x=1300, y=350, trigger_x=1100),
            
            # Mid-swamp
            SpawnPoint(EnemyType.ZOMBIE, x=1700, y=550, trigger_x=1500,
                      patrol_left=1650, patrol_right=1750),
            SpawnPoint(EnemyType.PARASITE_BUG, x=1900, y=400, trigger_x=1700),
            SpawnPoint(EnemyType.PARASITE_BUG, x=2100, y=300, trigger_x=1900),
            SpawnPoint(EnemyType.ZOMBIE, x=2300, y=550, trigger_x=2100,
                      patrol_left=2250, patrol_right=2350),
            
            # Checkpoint clearing
            SpawnPoint(EnemyType.ZOMBIE, x=2700, y=550, trigger_x=2500,
                      patrol_left=2650, patrol_right=2750),
            SpawnPoint(EnemyType.SOLDIER, x=3000, y=540, trigger_x=2800,
                      patrol_left=2950, patrol_right=3050),
            
            # Dense fog area 2
            SpawnPoint(EnemyType.PARASITE_BUG, x=3400, y=350, trigger_x=3200),
            SpawnPoint(EnemyType.ZOMBIE, x=3600, y=550, trigger_x=3400,
                      patrol_left=3550, patrol_right=3650),
            SpawnPoint(EnemyType.PARASITE_BUG, x=3800, y=400, trigger_x=3600),
            SpawnPoint(EnemyType.SOLDIER, x=4100, y=540, trigger_x=3900,
                      patrol_left=4050, patrol_right=4150),
            SpawnPoint(EnemyType.ZOMBIE, x=4300, y=550, trigger_x=4100,
                      patrol_left=4250, patrol_right=4350),
            
            # Final fog (max density)
            SpawnPoint(EnemyType.PARASITE_BUG, x=4600, y=350, trigger_x=4400),
            SpawnPoint(EnemyType.PARASITE_BUG, x=4800, y=400, trigger_x=4600),
            SpawnPoint(EnemyType.ZOMBIE, x=5000, y=550, trigger_x=4800,
                      patrol_left=4950, patrol_right=5050),
            SpawnPoint(EnemyType.SOLDIER, x=5300, y=540, trigger_x=5100,
                      patrol_left=5250, patrol_right=5350),
            SpawnPoint(EnemyType.PARASITE_BUG, x=5500, y=300, trigger_x=5300),
        ]
        
        # Item locations
        self.item_locations = [
            ItemLocation("M", x=500, y=520, hidden=False),
            ItemLocation("R", x=1200, y=480, hidden=False),   # First Rapid Fire!
            ItemLocation("S", x=2000, y=500, hidden=False),
            ItemLocation("B", x=2600, y=510, hidden=False),
            ItemLocation("M", x=3300, y=520, hidden=False),
            ItemLocation("R", x=3900, y=490, hidden=False),
            ItemLocation("S", x=4700, y=500, hidden=False),
            ItemLocation("B", x=5200, y=510, hidden=False),
            # Extra Cure items (swamp has more healing resources)
            ItemLocation("C", x=1500, y=350, hidden=True),   # Hidden Cure
            ItemLocation("C", x=4000, y=400, hidden=True),   # Hidden Cure
        ]
        
        self.checkpoint_x = 3000.0
        self.boss_trigger_x = 5600.0
        
        logger.info("Stage 3 'Toxic Swamp' created")
    
    def update(
        self, delta_time: float, player=None, camera_x: float = 0.0
    ) -> None:
        """Update with Miasma fog damage."""
        super().update(delta_time, player, camera_x)
        
        if not self.is_active or not player:
            return
        
        # Check if player is in fog
        px, py = player.get_position() if hasattr(player, 'get_position') else (0, 0)
        
        in_fog = False
        fog_intensity = 0.0
        
        for fog_start, fog_end, intensity in self._fog_zones:
            if fog_start <= px <= fog_end:
                in_fog = True
                fog_intensity = intensity
                break
        
        # Check safe bubbles
        in_safe_bubble = False
        for bx, by, radius in self._safe_bubbles:
            import math
            dist = math.sqrt((px - bx)**2 + (py - by)**2)
            if dist <= radius:
                in_safe_bubble = True
                break
        
        # Apply infection from fog if not in safe bubble
        if in_fog and not in_safe_bubble and hasattr(player, 'add_infection'):
            infection_amount = INFECTION_PER_SECOND_IN_FOG * fog_intensity * delta_time
            player.add_infection(infection_amount, "miasma_fog")
            
            if infection_amount > 0.05:  # Only log significant amounts
                logger.debug(
                    f"Stage 3: Fog infection +{infection_amount:.2f}% "
                    f"(intensity={fog_intensity:.1f})"
                )
    
    def get_fog_intensity_at(self, x: float) -> float:
        """Get fog intensity at a position."""
        for fog_start, fog_end, intensity in self._fog_zones:
            if fog_start <= x <= fog_end:
                # Check nearby safe bubbles
                for bx, by, radius in self._safe_bubbles:
                    if abs(x - bx) < radius:
                        return max(0.0, intensity - 0.5)
                return intensity
        return 0.0
    
    def get_safe_bubble_at(self, x: float, y: float) -> bool:
        """Check if position is in a safe bubble."""
        for bx, by, radius in self._safe_bubbles:
            import math
            if math.sqrt((x - bx)**2 + (y - by)**2) <= radius:
                return True
        return False
    
    def load(self) -> None:
        """Load stage 3."""
        logger.info("Loading Stage 3: Toxic Swamp...")
        self._event_system.emit("MUSIC_CHANGED", track_key=self.stage_data.music_key)
        logger.info("Stage 3 loaded")
    
    def unload(self) -> None:
        """Unload stage 3."""
        logger.info("Unloading Stage 3")
    
    def get_background_layers(self) -> List[Dict]:
        """Get swamp background layers."""
        return [
            {
                "path": "backgrounds/stage3_swamp.png",
                "scroll_speed": 0.15,
                "y_offset": 0,
                "alpha": 0.4,
                "description": "Distant swamp with pus waterfall"
            },
            {
                "path": "backgrounds/stage3_swamp.png",
                "scroll_speed": 0.4,
                "y_offset": 0,
                "alpha": 0.7,
                "description": "Mid-ground trees with eyes"
            },
            {
                "path": "backgrounds/stage3_swamp.png",
                "scroll_speed": 1.0,
                "y_offset": 0,
                "alpha": 1.0,
                "description": "Foreground mushrooms and bones"
            },
        ]
    
    def get_environmental_hazards(self) -> List[Dict]:
        """Get swamp hazards."""
        return [
            {
                "type": "acid_pool",
                "x": 700,
                "y": 575,
                "width": 150,
                "height": 20,
                "damage": 1,
                "description": "Bubbling acid pool"
            },
            {
                "type": "acid_pool",
                "x": 2400,
                "y": 575,
                "width": 100,
                "height": 20,
                "damage": 1,
                "description": "Small acid puddle"
            },
            {
                "type": "thorn_bush",
                "x": 3700,
                "y": 560,
                "width": 80,
                "height": 40,
                "damage": 1,
                "description": "Poison thorn bush"
            },
            {
                "type": "acid_pool",
                "x": 5000,
                "y": 575,
                "width": 200,
                "height": 20,
                "damage": 2,
                "description": "Large acid lake"
            },
        ]