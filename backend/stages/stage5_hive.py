"""
Stage 5: Tâm Địa Ngục (Hive Heart) for CONTRA: HỒNG THỦY KÝ SINH.
Final stage - The living womb of Red Talon.
"""

import logging
from typing import List, Dict

from backend.config import StageID, EnemyType
from backend.stages.stage_base import (
    StageBase, StageData, SpawnPoint, ItemLocation
)

logger = logging.getLogger(__name__)


class Stage5Hive(StageBase):
    """
    Stage 5: Tâm Địa Ngục Red Talon - Cung Điện Thịt Sống
    
    Background: Living organic womb, pulsing red flesh walls,
    giant veins, faces trapped in walls screaming, rivers of blood.
    
    Enemies: Elite Soldiers, Parasite Bugs, Energy Fortresses
    Boss: Hive Heart (Final Boss)
    Items: B, X, C (survival items)
    
    Length: 8000px (longest final stage)
    Checkpoint: x=6000 (before final boss)
    
    Special Mechanics:
    - PULSING WALLS: Walls constrict periodically, reducing safe area
    - BLOOD RIVERS: Flowing blood slows player and causes infection
    - FACES IN WALLS: Grab at player when passing near (must shoot to escape)
    - FALLING FLESH: Chunks of ceiling flesh fall (like stage 4 debris)
    - HEARTBEAT: Screen pulses with boss heartbeat (gets faster near boss)
    - FINAL GAUNTLET: 2000px of intense combat before final boss
    """
    
    def __init__(self) -> None:
        super().__init__()
        
        self.stage_data = StageData(
            stage_id=StageID.HIVE,
            name="Tâm Địa Ngục Red Talon - Cung Điện Thịt Sống",
            background_key="stage5",
            music_key="stage5",
            boss_id=5,
            has_fog=True,
            scroll_speed=0.8,  # Slow and oppressive
            stage_length=8000.0,
            ground_y=650.0,
        )
        
        # Heartbeat pulsing (intensifies as player approaches boss)
        self._heartbeat_timer: float = 0.0
        self._heartbeat_interval: float = 2.0  # Seconds between beats
        self._heartbeat_intensity: float = 0.0
        
        # Pulsing wall zones
        self._wall_pulse_zones: List[tuple] = [
            (500, 1500, 0.3),    # (x_start, x_end, pulse_strength)
            (2000, 3500, 0.5),
            (4000, 5500, 0.7),
            (6000, 7500, 0.9),   # Near boss = intense pulsing
        ]
        
        # Blood river zones
        self._blood_rivers: List[tuple] = [
            (300, 600),     # (x_start, x_end)
            (1800, 2200),
            (3200, 3800),
            (5000, 5600),
        ]
        
        # Face trap positions
        self._face_traps: List[float] = [
            700, 1500, 2400, 3300, 4200, 5100, 5800, 6700
        ]
        
        # Spawn points (HEAVY - final stage!)
        self.spawn_points = [
            # Entrance to the hive
            SpawnPoint(EnemyType.SOLDIER, x=300, y=610, trigger_x=100,
                      patrol_left=250, patrol_right=350),
            SpawnPoint(EnemyType.PARASITE_BUG, x=500, y=400, trigger_x=300),
            
            # Corridor of flesh 1
            SpawnPoint(EnemyType.SOLDIER, x=800, y=610, trigger_x=600,
                      patrol_left=750, patrol_right=850),
            SpawnPoint(EnemyType.PARASITE_BUG, x=1000, y=350, trigger_x=800),
            SpawnPoint(EnemyType.SOLDIER, x=1200, y=610, trigger_x=1000,
                      patrol_left=1150, patrol_right=1250),
            
            # Chamber 1
            SpawnPoint(EnemyType.PARASITE_BUG, x=1600, y=400, trigger_x=1400),
            SpawnPoint(EnemyType.SOLDIER, x=1800, y=610, trigger_x=1600,
                      patrol_left=1750, patrol_right=1850),
            SpawnPoint(EnemyType.SOLDIER, x=2000, y=610, trigger_x=1800,
                      patrol_left=1950, patrol_right=2050),
            SpawnPoint(EnemyType.PARASITE_BUG, x=2200, y=350, trigger_x=2000),
            
            # Vein corridor
            SpawnPoint(EnemyType.SOLDIER, x=2500, y=610, trigger_x=2300,
                      patrol_left=2450, patrol_right=2550),
            SpawnPoint(EnemyType.PARASITE_BUG, x=2700, y=400, trigger_x=2500),
            SpawnPoint(EnemyType.SOLDIER, x=2900, y=610, trigger_x=2700,
                      patrol_left=2850, patrol_right=2950),
            
            # Chamber 2 (energy fortress!)
            SpawnPoint(EnemyType.TURRET, x=3300, y=580, trigger_x=3100),
            SpawnPoint(EnemyType.SOLDIER, x=3500, y=610, trigger_x=3300,
                      patrol_left=3450, patrol_right=3550),
            SpawnPoint(EnemyType.PARASITE_BUG, x=3700, y=350, trigger_x=3500),
            SpawnPoint(EnemyType.TURRET, x=3900, y=580, trigger_x=3700),
            
            # Approach to heart
            SpawnPoint(EnemyType.SOLDIER, x=4300, y=610, trigger_x=4100,
                      patrol_left=4250, patrol_right=4350),
            SpawnPoint(EnemyType.PARASITE_BUG, x=4500, y=400, trigger_x=4300),
            SpawnPoint(EnemyType.SOLDIER, x=4700, y=610, trigger_x=4500,
                      patrol_left=4650, patrol_right=4750),
            SpawnPoint(EnemyType.PARASITE_BUG, x=4900, y=350, trigger_x=4700),
            
            # Heart chamber entrance
            SpawnPoint(EnemyType.TURRET, x=5300, y=580, trigger_x=5100),
            SpawnPoint(EnemyType.SOLDIER, x=5500, y=610, trigger_x=5300,
                      patrol_left=5450, patrol_right=5550),
            SpawnPoint(EnemyType.PARASITE_BUG, x=5700, y=400, trigger_x=5500),
            
            # Final gauntlet (INTENSE)
            SpawnPoint(EnemyType.TURRET, x=6100, y=580, trigger_x=5900),
            SpawnPoint(EnemyType.SOLDIER, x=6300, y=610, trigger_x=6100,
                      patrol_left=6250, patrol_right=6350),
            SpawnPoint(EnemyType.PARASITE_BUG, x=6500, y=350, trigger_x=6300),
            SpawnPoint(EnemyType.SOLDIER, x=6700, y=610, trigger_x=6500,
                      patrol_left=6650, patrol_right=6750),
            SpawnPoint(EnemyType.PARASITE_BUG, x=6900, y=400, trigger_x=6700),
            SpawnPoint(EnemyType.TURRET, x=7100, y=580, trigger_x=6900),
        ]
        
        # Item locations (survival-focused)
        self.item_locations = [
            ItemLocation("M", x=400, y=560, hidden=False),
            ItemLocation("B", x=1100, y=550, hidden=False),   # Barrier
            ItemLocation("M", x=1900, y=560, hidden=False),
            ItemLocation("B", x=2600, y=550, hidden=False),   # Barrier
            ItemLocation("M", x=3400, y=560, hidden=False),
            ItemLocation("B", x=4400, y=550, hidden=False),   # Barrier
            ItemLocation("X", x=5200, y=540, hidden=False),   # Bomb Launcher
            ItemLocation("B", x=6000, y=550, hidden=False),   # Barrier before boss
            ItemLocation("X", x=6800, y=540, hidden=False),   # Bomb Launcher
            # Multiple Cure items (final stage is generous with healing)
            ItemLocation("C", x=1400, y=400, hidden=True),
            ItemLocation("C", x=3000, y=420, hidden=True),
            ItemLocation("C", x=4800, y=400, hidden=True),
            ItemLocation("C", x=6400, y=410, hidden=True),
        ]
        
        self.checkpoint_x = 6000.0
        self.boss_trigger_x = 7500.0
        
        logger.info("Stage 5 'Hive Heart' created")
    
    def update(
        self, delta_time: float, player=None, camera_x: float = 0.0
    ) -> None:
        """Update with hive-specific mechanics."""
        super().update(delta_time, player, camera_x)
        
        if not self.is_active:
            return
        
        # Heartbeat pulsing
        self._update_heartbeat(delta_time, camera_x)
        
        if not player:
            return
        
        px = player.x if hasattr(player, 'x') else 0
        py = player.y if hasattr(player, 'y') else 0
        
        # Wall pulsing
        for wall_start, wall_end, strength in self._wall_pulse_zones:
            if wall_start <= px <= wall_end:
                if hasattr(player, 'x'):
                    # Push player away from nearest wall
                    center = (wall_start + wall_end) / 2
                    push_dir = 1 if px > center else -1
                    player.x += push_dir * strength * 1.5 * delta_time * 60
        
        # Blood river infection
        for river_start, river_end in self._blood_rivers:
            if river_start <= px <= river_end and py > 580:
                if hasattr(player, 'add_infection'):
                    player.add_infection(1.5 * delta_time, "blood_river")
        
        # Face traps
        for face_x in self._face_traps:
            if abs(px - face_x) < 30 and py > 500:
                if hasattr(player, 'take_damage'):
                    # Faces grab player - must shoot to break free
                    logger.debug(f"Stage 5: Face trap at x={face_x} grabbed player!")
                    # Player takes small damage and is slowed
                    player.take_damage("face_trap")
    
    def _update_heartbeat(self, delta_time: float, camera_x: float) -> None:
        """Update heartbeat pulsing based on proximity to boss."""
        # Heartbeat gets faster and stronger near the boss
        distance_to_boss = max(0, self.boss_trigger_x - camera_x)
        max_distance = self.boss_trigger_x
        
        # Intensity: 0 (far) → 1 (near boss)
        self._heartbeat_intensity = 1.0 - (distance_to_boss / max_distance)
        
        # Beat interval: 2.0s (far) → 0.5s (near boss)
        self._heartbeat_interval = 2.0 - (self._heartbeat_intensity * 1.5)
        
        self._heartbeat_timer -= delta_time
        if self._heartbeat_timer <= 0:
            self._heartbeat_timer = self._heartbeat_interval
            
            # Emit heartbeat pulse
            if self._heartbeat_intensity > 0.3:
                self._event_system.emit(
                    "HEARTBEAT_PULSE",
                    intensity=self._heartbeat_intensity
                )
                
                # Screen shake on intense beats
                if self._heartbeat_intensity > 0.7:
                    self._event_system.emit(
                        "SCREEN_SHAKE",
                        intensity=self._heartbeat_intensity * 3,
                        duration=0.15
                    )
    
    def get_heartbeat_intensity(self) -> float:
        """Get current heartbeat intensity (0-1)."""
        return self._heartbeat_intensity
    
    def is_blood_river(self, x: float, y: float) -> bool:
        """Check if position is in a blood river."""
        if y < 580:
            return False
        for start, end in self._blood_rivers:
            if start <= x <= end:
                return True
        return False
    
    def is_face_trap(self, x: float, y: float) -> bool:
        """Check if position triggers a face trap."""
        if y < 500:
            return False
        for face_x in self._face_traps:
            if abs(x - face_x) < 30:
                return True
        return False
    
    def load(self) -> None:
        """Load stage 5."""
        logger.info("Loading Stage 5: Hive Heart...")
        self._event_system.emit("MUSIC_CHANGED", track_key=self.stage_data.music_key)
        logger.info("Stage 5 loaded")
    
    def unload(self) -> None:
        """Unload stage 5."""
        logger.info("Unloading Stage 5")
    
    def get_background_layers(self) -> List[Dict]:
        """Get hive background layers."""
        return [
            {
                "path": "backgrounds/stage5_hive.png",
                "scroll_speed": 0.05,
                "y_offset": 0,
                "alpha": 0.6,
                "description": "Distant womb ceiling with veins"
            },
            {
                "path": "backgrounds/stage5_hive.png",
                "scroll_speed": 0.2,
                "y_offset": 0,
                "alpha": 0.8,
                "description": "Pulsing flesh walls with faces"
            },
            {
                "path": "backgrounds/stage5_hive.png",
                "scroll_speed": 1.0,
                "y_offset": 0,
                "alpha": 1.0,
                "description": "Foreground blood rivers and flesh ground"
            },
        ]
    
    def get_environmental_hazards(self) -> List[Dict]:
        """Get hive hazards."""
        return [
            {
                "type": "acid_drip",
                "x": 800,
                "y": 300,
                "width": 15,
                "height": 200,
                "damage": 1,
                "description": "Digestive acid dripping from ceiling"
            },
            {
                "type": "spike_trap",
                "x": 2200,
                "y": 600,
                "width": 60,
                "height": 50,
                "damage": 2,
                "interval": 2.0,
                "description": "Bone spikes erupting from floor"
            },
            {
                "type": "tendril_swipe",
                "x": 3800,
                "y": 400,
                "width": 100,
                "height": 150,
                "damage": 2,
                "interval": 3.0,
                "description": "Giant tendril swiping across"
            },
            {
                "type": "acid_drip",
                "x": 5500,
                "y": 280,
                "width": 20,
                "height": 250,
                "damage": 2,
                "description": "Heavy acid flow"
            },
        ]