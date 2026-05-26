"""
Stage Manager for CONTRA: HỒNG THỦY KÝ SINH.
Handles stage loading, transitions, and lifecycle management.
"""

from typing import Dict, Optional, Type
import logging

from backend.config import StageID
from backend.core.event_system import EventSystem, GameEvent
from backend.stages.stage_base import StageBase

logger = logging.getLogger(__name__)


class StageManager:
    """
    Manages all game stages.
    
    Features:
    - Stage factory (creates correct stage for each level)
    - Stage loading/unloading
    - Stage progression (current → next)
    - Checkpoint management
    """
    
    _instance: Optional["StageManager"] = None
    
    def __new__(cls) -> "StageManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self) -> None:
        if self._initialized:
            return
        
        self._events = EventSystem()
        
        # Stage class registry
        self._stage_classes: Dict[StageID, Type[StageBase]] = {}
        
        # Current stage
        self._current_stage: Optional[StageBase] = None
        self._current_stage_id: Optional[StageID] = None
        
        # Stage history
        self._completed_stages: set = set()
        
        # Register stages
        self._register_stages()
        
        self._initialized = True
        logger.info("StageManager initialized")
    
    def _register_stages(self) -> None:
        """Register all stage classes."""
        from backend.stages.stage1_city import Stage1City
        from backend.stages.stage2_lab import Stage2Lab
        from backend.stages.stage3_swamp import Stage3Swamp
        from backend.stages.stage4_factory import Stage4Factory
        from backend.stages.stage5_hive import Stage5Hive
        
        self._stage_classes = {
            StageID.CITY: Stage1City,
            StageID.LAB: Stage2Lab,
            StageID.SWAMP: Stage3Swamp,
            StageID.FACTORY: Stage4Factory,
            StageID.HIVE: Stage5Hive,
        }
        
        logger.info(f"Registered {len(self._stage_classes)} stages")
    
    def load_stage(self, stage_id: StageID) -> Optional[StageBase]:
        """
        Load and start a specific stage.
        
        Args:
            stage_id: The stage to load
            
        Returns:
            The loaded stage, or None if failed
        """
        # Convert integers or string values to StageID if needed
        if not isinstance(stage_id, StageID):
            try:
                stage_id = StageID(stage_id)
            except (ValueError, TypeError):
                logger.error(f"Invalid stage ID: {stage_id}")
                return None
        # Unload current stage
        if self._current_stage:
            self.unload_current_stage()
        
        if stage_id not in self._stage_classes:
            logger.error(f"Unknown stage ID: {stage_id}")
            return None
        
        try:
            # Create and load stage
            stage_class = self._stage_classes[stage_id]
            stage = stage_class()
            stage.load()
            stage.start()
            
            self._current_stage = stage
            self._current_stage_id = stage_id
            
            logger.info(f"Stage {stage_id.value} loaded: {stage.get_stage_name()}")
            
            self._events.emit(
                GameEvent.STAGE_STARTED,
                stage_id=stage_id.value,
                stage_name=stage.get_stage_name(),
            )
            
            return stage
            
        except Exception as e:
            logger.error(f"Failed to load stage {stage_id}: {e}", exc_info=True)
            return None
    
    def unload_current_stage(self) -> None:
        """Unload the current stage."""
        if self._current_stage:
            stage_id = self._current_stage.get_stage_id()
            self._current_stage.unload()
            self._current_stage = None
            self._current_stage_id = None
            logger.info(f"Stage {stage_id.value} unloaded")
    
    def get_current_stage(self) -> Optional[StageBase]:
        """Get the currently active stage."""
        return self._current_stage
    
    def get_current_stage_id(self) -> Optional[StageID]:
        """Get the current stage ID."""
        return self._current_stage_id
    
    def complete_current_stage(self) -> None:
        """Mark current stage as completed."""
        if self._current_stage and self._current_stage_id:
            self._completed_stages.add(self._current_stage_id)
            self._current_stage.complete()
            
            logger.info(
                f"Stage {self._current_stage_id.value} completed! "
                f"Total completed: {len(self._completed_stages)}/5"
            )
    
    def get_next_stage_id(self) -> Optional[StageID]:
        """Get the next stage ID in sequence."""
        if not self._current_stage_id:
            return StageID.CITY
        
        next_value = self._current_stage_id.value + 1
        if next_value > 5:
            return None  # All stages completed
        
        return StageID(next_value)
    
    def advance_to_next_stage(self) -> Optional[StageBase]:
        """
        Complete current stage and load the next one.
        
        Returns:
            The next stage, or None if all stages completed
        """
        self.complete_current_stage()
        
        next_stage_id = self.get_next_stage_id()
        if next_stage_id is None:
            logger.info("ALL STAGES COMPLETED!")
            self._events.emit("ALL_STAGES_COMPLETED")
            return None
        
        return self.load_stage(next_stage_id)
    
    def is_stage_completed(self, stage_id: StageID) -> bool:
        """Check if a stage has been completed."""
        return stage_id in self._completed_stages
    
    def is_stage_unlocked(self, stage_id: StageID) -> bool:
        """Check if a stage is unlocked for play."""
        if stage_id == StageID.CITY:
            return True
        return StageID(stage_id.value - 1) in self._completed_stages
    
    def get_completed_count(self) -> int:
        """Get number of completed stages."""
        return len(self._completed_stages)
    
    def get_total_stages(self) -> int:
        """Get total number of stages."""
        return len(self._stage_classes)
    
    def update(self, delta_time: float, player=None) -> None:
        """
        Update the current stage.
        
        Args:
            delta_time: Time since last frame
            player: Player reference
        """
        if self._current_stage and self._current_stage.is_active:
            camera_x = player.x - 300 if player and hasattr(player, 'x') else 0
            self._current_stage.update(delta_time, player, max(0, camera_x))
    
    def reset(self) -> None:
        """Reset stage manager (new game)."""
        self.unload_current_stage()
        self._completed_stages.clear()
        logger.info("StageManager reset")
    
    def get_all_stage_info(self) -> dict:
        """Get info about all stages."""
        info = {}
        for stage_id in StageID:
            info[stage_id.value] = {
                "name": stage_id.name,
                "completed": self.is_stage_completed(stage_id),
                "unlocked": self.is_stage_unlocked(stage_id),
                "is_current": stage_id == self._current_stage_id,
            }
        return info
    
    def get_stats(self) -> dict:
        """Get stage manager statistics."""
        return {
            "current_stage": self._current_stage_id.value if self._current_stage_id else None,
            "completed_stages": self.get_completed_count(),
            "total_stages": self.get_total_stages(),
            "all_completed": self.get_completed_count() >= self.get_total_stages(),
        }