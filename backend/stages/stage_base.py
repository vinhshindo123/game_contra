"""
Abstract Base Class for all Stages in CONTRA: HỒNG THỦY KÝ SINH.
Defines the interface for all 5 game stages.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import logging

from backend.config import (
    StageID,
    STAGE_NAMES,
    BACKGROUND_PATHS,
    AUDIO_PATHS,
    EnemyType,
)
from backend.core.event_system import EventSystem, GameEvent

logger = logging.getLogger(__name__)


@dataclass
class StageData:
    """Configuration data for a stage."""
    stage_id: StageID
    name: str
    background_key: str
    music_key: str
    boss_id: int
    has_fog: bool = False
    has_darkness: bool = False
    has_conveyor: bool = False
    has_crushing: bool = False
    scroll_speed: float = 1.0
    stage_length: float = 5000.0  # Total length in pixels
    ground_y: float = 600.0


@dataclass
class SpawnPoint:
    """Defines where and when an enemy spawns."""
    enemy_type: EnemyType
    x: float
    y: float
    trigger_x: float  # Spawn when camera reaches this X
    patrol_left: float = 0
    patrol_right: float = 0
    delay: float = 0.0  # Seconds delay before spawning


@dataclass
class ItemLocation:
    """Defines a fixed item location in the stage."""
    symbol: str
    x: float
    y: float
    hidden: bool = False  # Hidden items need to be discovered


@dataclass
class StageBase(ABC):
    """
    Abstract base class for all game stages.
    
    Each stage defines:
    - Background and music
    - Enemy spawn points and waves
    - Item locations
    - Environmental hazards
    - Boss encounter trigger
    - Stage-specific mechanics (fog, darkness, conveyor belts, etc.)
    
    Lifecycle:
    1. load() - Prepare stage resources
    2. start() - Begin stage gameplay
    3. update() - Called each frame
    4. complete() - Stage cleared
    5. unload() - Clean up resources
    """
    
    # Stage identity
    stage_data: StageData = field(default_factory=lambda: StageData(
        stage_id=StageID.CITY,
        name="Unknown Stage",
        background_key="stage1",
        music_key="stage1",
        boss_id=1,
    ))
    
    # State
    is_active: bool = False
    is_loaded: bool = False
    is_completed: bool = False
    camera_x: float = 0.0  # Current camera position
    
    # Spawn management
    spawn_points: List[SpawnPoint] = field(default_factory=list)
    item_locations: List[ItemLocation] = field(default_factory=list)
    spawned_enemies: set = field(default_factory=set)  # Track spawned enemies
    
    # Wave system
    current_wave: int = 0
    total_waves: int = 0
    waves_cleared: bool = False
    
    # Boss
    boss_spawned: bool = False
    boss_defeated: bool = False
    boss_trigger_x: float = 4500.0  # Camera X position to trigger boss
    
    # Checkpoints
    checkpoint_x: float = 0.0
    checkpoint_reached: bool = False
    
    # References
    _event_system: EventSystem = field(default_factory=EventSystem, repr=False)
    _player_ref: Optional[object] = field(default=None, repr=False)
    
    def __post_init__(self) -> None:
        """Initialize after creation."""
        logger.info(f"Stage created: {self.stage_data.name}")
    
    # ==================== LIFECYCLE ====================
    
    @abstractmethod
    def load(self) -> None:
        """
        Load stage resources.
        Called once when stage is first entered.
        """
        pass
    
    @abstractmethod
    def unload(self) -> None:
        """
        Unload stage resources.
        Called when leaving the stage.
        """
        pass
    
    def start(self) -> None:
        """Start the stage gameplay."""
        self.is_active = True
        self.is_loaded = True
        self.is_completed = False
        self.camera_x = 0.0
        self.current_wave = 0
        self.waves_cleared = False
        self.boss_spawned = False
        self.boss_defeated = False
        self.spawned_enemies.clear()
        
        logger.info(f"Stage started: {self.stage_data.name}")
        
        self._event_system.emit(
            GameEvent.STAGE_STARTED,
            stage_id=self.stage_data.stage_id.value,
            stage_name=self.stage_data.name,
        )
    
    def update(
        self,
        delta_time: float,
        player: Optional[object] = None,
        camera_x: float = 0.0
    ) -> None:
        """
        Update stage each frame.
        
        Args:
            delta_time: Time since last frame
            player: Player reference
            camera_x: Current camera X position
        """
        if not self.is_active:
            return
        
        self._player_ref = player
        self.camera_x = camera_x
        
        # Check spawn points
        self._check_spawn_points()
        
        # Check checkpoint
        self._check_checkpoint()
        
        # Check boss trigger
        if not self.boss_spawned and self.camera_x >= self.boss_trigger_x:
            self._trigger_boss()
        
        # Check stage completion
        if self.boss_defeated and not self.is_completed:
            self.complete()
    
    def complete(self) -> None:
        """Complete the stage."""
        self.is_completed = True
        self.is_active = False
        
        logger.info(f"Stage completed: {self.stage_data.name}!")
        
        self._event_system.emit(
            GameEvent.STAGE_COMPLETED,
            stage_id=self.stage_data.stage_id.value,
            stage_name=self.stage_data.name,
        )
    
    def fail(self) -> None:
        """Handle stage failure (player died with no lives)."""
        self.is_active = False
        
        logger.info(f"Stage failed: {self.stage_data.name}")
        
        self._event_system.emit(
            GameEvent.STAGE_FAILED,
            stage_id=self.stage_data.stage_id.value,
            stage_name=self.stage_data.name,
        )
    
    # ==================== SPAWN SYSTEM ====================
    
    def _check_spawn_points(self) -> None:
        """Check and trigger spawn points based on camera position."""
        for spawn in self.spawn_points:
            spawn_key = (spawn.enemy_type, spawn.x, spawn.y, spawn.trigger_x)
            
            if spawn_key not in self.spawned_enemies:
                if self.camera_x >= spawn.trigger_x - 100:  # Spawn slightly before visible
                    self._trigger_spawn(spawn)
                    self.spawned_enemies.add(spawn_key)
    
    def _trigger_spawn(self, spawn: SpawnPoint) -> None:
        """
        Trigger an enemy spawn.
        
        Args:
            spawn: SpawnPoint configuration
        """
        logger.debug(
            f"Stage: Spawning {spawn.enemy_type.name} at ({spawn.x}, {spawn.y})"
        )
        
        self._event_system.emit(
            GameEvent.REQUEST_ENEMY_SPAWN,
            enemy_type=spawn.enemy_type.name,
            x=spawn.x,
            y=spawn.y,
            patrol_left=spawn.patrol_left,
            patrol_right=spawn.patrol_right,
        )
    
    def get_spawn_count(self) -> int:
        """Get total number of spawn points."""
        return len(self.spawn_points)
    
    def get_spawned_count(self) -> int:
        """Get number of enemies spawned so far."""
        return len(self.spawned_enemies)
    
    def get_remaining_spawns(self) -> int:
        """Get number of enemies yet to spawn."""
        return len(self.spawn_points) - len(self.spawned_enemies)
    
    # ==================== ITEM SYSTEM ====================
    
    def get_item_locations(self) -> List[ItemLocation]:
        """Get all item locations in the stage."""
        return self.item_locations
    
    def get_item_at(self, x: float, y: float, radius: float = 50) -> Optional[ItemLocation]:
        """
        Get an item at a specific location.
        
        Args:
            x, y: Search position
            radius: Search radius
            
        Returns:
            ItemLocation if found, None otherwise
        """
        for item in self.item_locations:
            import math
            dist = math.sqrt((item.x - x)**2 + (item.y - y)**2)
            if dist <= radius:
                return item
        return None
    
    # ==================== BOSS SYSTEM ====================
    
    def _trigger_boss(self) -> None:
        """Trigger the boss encounter."""
        self.boss_spawned = True
        
        logger.warning(
            f"BOSS TRIGGERED: Stage {self.stage_data.stage_id.value} - "
            f"{self.stage_data.name}"
        )
        
        self._event_system.emit(
            GameEvent.BOSS_ENCOUNTER_START,
            stage_id=self.stage_data.stage_id.value,
            boss_id=self.stage_data.boss_id,
        )
    
    def on_boss_defeated(self) -> None:
        """Handle boss defeat."""
        self.boss_defeated = True
        
        logger.info(
            f"Boss defeated in stage {self.stage_data.stage_id.value}!"
        )
        
        self._event_system.emit(
            GameEvent.BOSS_DEFEATED,
            stage_id=self.stage_data.stage_id.value,
        )
    
    # ==================== CHECKPOINT ====================
    
    def _check_checkpoint(self) -> None:
        """Check if player has reached a checkpoint."""
        if not self.checkpoint_reached and self.camera_x >= self.checkpoint_x:
            self.checkpoint_reached = True
            
            logger.info(
                f"Checkpoint reached at x={self.checkpoint_x} in "
                f"stage {self.stage_data.stage_id.value}"
            )
            
            self._event_system.emit(
                GameEvent.CHECKPOINT_REACHED,
                stage_id=self.stage_data.stage_id.value,
                x=self.checkpoint_x,
            )
    
    # ==================== ENVIRONMENT ====================
    
    @abstractmethod
    def get_background_layers(self) -> List[Dict]:
        """
        Get parallax background layers.
        
        Returns:
            List of dicts with: path, scroll_speed, y_offset, alpha
        """
        pass
    
    @abstractmethod
    def get_environmental_hazards(self) -> List[Dict]:
        """
        Get stage-specific environmental hazards.
        
        Returns:
            List of hazard configs
        """
        pass
    
    def get_ground_y_at(self, x: float) -> float:
        """
        Get ground Y position at a specific X coordinate.
        Override for stages with uneven terrain.
        
        Args:
            x: X position
            
        Returns:
            Ground Y position
        """
        return self.stage_data.ground_y
    
    def is_position_safe(self, x: float, y: float) -> bool:
        """
        Check if a position is safe (not inside a hazard).
        
        Args:
            x, y: Position to check
            
        Returns:
            True if position is safe
        """
        return True  # Override in stages with hazards
    
    # ==================== UTILITY ====================
    
    def get_stage_id(self) -> StageID:
        """Get the stage ID."""
        return self.stage_data.stage_id
    
    def get_stage_name(self) -> str:
        """Get the stage name."""
        return self.stage_data.name
    
    def get_background_key(self) -> str:
        """Get the background asset key."""
        return self.stage_data.background_key
    
    def get_music_key(self) -> str:
        """Get the music track key."""
        return self.stage_data.music_key
    
    def is_boss_triggered(self) -> bool:
        """Check if boss has been triggered."""
        return self.boss_spawned
    
    def get_progress(self) -> float:
        """
        Get stage progress as percentage (0.0 to 1.0).
        
        Returns:
            Progress percentage
        """
        if self.stage_data.stage_length <= 0:
            return 0.0
        return min(1.0, self.camera_x / self.stage_data.stage_length)
    
    def to_dict(self) -> dict:
        return {
            "stage_id": self.stage_data.stage_id.value,
            "name": self.stage_data.name,
            "background_key": self.stage_data.background_key,  
            "ground_y": self.stage_data.ground_y,               
            "stage_length": self.stage_data.stage_length,       
            "background_layers": self.get_background_layers(),   
            "hazards": self.get_environmental_hazards(),         
            "is_active": self.is_active,
            "is_completed": self.is_completed,
            "progress": self.get_progress(),
            "camera_x": round(self.camera_x, 1),
            "boss_spawned": self.boss_spawned,
            "boss_defeated": self.boss_defeated,
            "checkpoint_reached": self.checkpoint_reached,
            "has_darkness": self.stage_data.has_darkness,       
            "has_fog": self.stage_data.has_fog,                 
        }