"""
Enemy Spawner for CONTRA: HỒNG THỦY KÝ SINH.
Manages enemy creation, pooling, waves, and lifecycle.
"""

from typing import Dict, List, Optional, Tuple, Type
import logging
import random

from backend.config import EnemyType
from backend.core.event_system import EventSystem, GameEvent
from backend.enemies.enemy_base import EnemyBase
from backend.enemies.enemy_data import EnemyDatabase, EnemyData

logger = logging.getLogger(__name__)


# Map of enemy types to their classes (lazy import to avoid circular imports)
def _get_enemy_class(enemy_type: EnemyType) -> Type[EnemyBase]:
    """Get the class for an enemy type."""
    from backend.enemies.enemy_soldier import EnemySoldier
    from backend.enemies.enemy_spider_bot import EnemySpiderBot
    from backend.enemies.enemy_whisperer import EnemyWhisperer
    from backend.enemies.enemy_zombie import EnemyZombie
    from backend.enemies.enemy_parasite_bug import EnemyParasiteBug
    
    class_map: Dict[EnemyType, Type[EnemyBase]] = {
        EnemyType.SOLDIER: EnemySoldier,
        EnemyType.SPIDER_BOT: EnemySpiderBot,
        EnemyType.WHISPERER: EnemyWhisperer,
        EnemyType.ZOMBIE: EnemyZombie,
        EnemyType.PARASITE_BUG: EnemyParasiteBug,
        EnemyType.TURRET: EnemySoldier,  # Placeholder
        EnemyType.STITCHED_WORKER: EnemySoldier,  # Placeholder
    }
    return class_map.get(enemy_type, EnemySoldier)


class EnemySpawner:
    """
    Manages spawning, tracking, and cleanup of all enemies.
    
    Features:
    - Factory-based enemy creation
    - Wave spawning
    - Automatic cleanup of dead/off-screen enemies
    - Drop table integration
    """
    
    # Singleton
    _instance: Optional["EnemySpawner"] = None
    
    def __new__(cls) -> "EnemySpawner":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self) -> None:
        if self._initialized:
            return
        
        self._events = EventSystem()
        self._events.subscribe(GameEvent.REQUEST_ENEMY_SPAWN, self._on_requested_spawn)
        
        # Active enemies
        self._enemies: List[EnemyBase] = []
        
        # Spawn queue for wave spawning
        self._spawn_queue: List[Tuple[EnemyType, float, float, dict]] = []
        self._spawn_timer: float = 0.0
        self._spawn_interval: float = 1.0  # Seconds between spawns
        
        # Wave management
        self._current_wave: int = 0
        self._total_waves: int = 0
        self._all_waves_complete: bool = False
        
        # Screen bounds
        self._screen_width: int = 1280
        self._screen_height: int = 720
        self._spawn_margin: int = 50  # Spawn outside screen
        
        self._initialized = True
        logger.info("EnemySpawner initialized")
    
    def spawn_enemy(
        self,
        enemy_type: EnemyType,
        x: float,
        y: float,
        **kwargs
    ) -> Optional[EnemyBase]:
        """
        Spawn a single enemy at the given position.
        
        Args:
            enemy_type: Type of enemy to spawn
            x, y: Spawn position
            **kwargs: Additional args passed to enemy constructor
            
        Returns:
            The spawned enemy, or None if failed
        """
        try:
            enemy_class = _get_enemy_class(enemy_type)
            enemy = enemy_class(x=x, y=y, **kwargs)
            
            self._enemies.append(enemy)
            
            logger.debug(
                f"Spawned {enemy_type.name} at ({x:.0f}, {y:.0f}) "
                f"[total active: {self.get_active_count()}]"
            )
            
            self._events.emit(
                GameEvent.ENEMY_SPAWNED,
                enemy_type=enemy_type.name,
                x=x, y=y,
                total_active=self.get_active_count()
            )
            
            return enemy
        except Exception as e:
            logger.error(f"Failed to spawn {enemy_type.name}: {e}")
            return None
    
    def spawn_wave(self, wave_config: List[Tuple[EnemyType, int, float, float]]) -> None:
        """
        Queue a wave of enemies.
        
        Args:
            wave_config: List of (enemy_type, count, x_range_start, x_range_end)
        """
        self._total_waves += 1
        self._current_wave += 1
        
        for enemy_type, count, x_start, x_end in wave_config:
            for _ in range(count):
                x = random.uniform(x_start, x_end)
                y = -50  # Spawn above screen (they drop down)
                self._spawn_queue.append((enemy_type, x, y, {}))
        
        logger.info(
            f"Wave {self._current_wave}/{self._total_waves} queued: "
            f"{sum(c[1] for c in wave_config)} enemies"
        )
    
    def spawn_from_config(
        self,
        spawn_points: List[Tuple[EnemyType, float, float, dict]]
    ) -> List[EnemyBase]:
        """
        Spawn enemies from a list of spawn point configs.
        
        Args:
            spawn_points: List of (enemy_type, x, y, kwargs) tuples
            
        Returns:
            List of spawned enemies
        """
        spawned = []
        for enemy_type, x, y, kwargs in spawn_points:
            enemy = self.spawn_enemy(enemy_type, x, y, **kwargs)
            if enemy:
                spawned.append(enemy)
        return spawned
    
    def update(self, delta_time: float, player: Optional[object] = None) -> None:
        """
        Update all enemies and process spawn queue.
        
        Args:
            delta_time: Time since last frame
            player: Reference to player for AI
        """
        # Process spawn queue
        self._process_spawn_queue(delta_time)
        
        # Update active enemies
        for enemy in self._enemies[:]:
            if enemy.is_active:
                enemy.update(delta_time, player)
            else:
                # Remove inactive enemies
                self._enemies.remove(enemy)
                logger.debug(
                    f"Removed inactive {enemy.enemy_type.name}. "
                    f"Remaining: {self.get_active_count()}"
                )
        
        # Check if all waves complete
        if self._total_waves > 0 and self.get_alive_count() == 0 and len(self._spawn_queue) == 0:
            if not self._all_waves_complete:
                self._all_waves_complete = True
                logger.info("All enemy waves cleared!")
                self._events.emit(GameEvent.ALL_ENEMIES_CLEARED)
    
    def _process_spawn_queue(self, delta_time: float) -> None:
        """Process queued spawns with timing."""
        if not self._spawn_queue:
            return
        
        self._spawn_timer -= delta_time
        if self._spawn_timer <= 0:
            self._spawn_timer = self._spawn_interval
            
            enemy_type, x, y, kwargs = self._spawn_queue.pop(0)
            self.spawn_enemy(enemy_type, x, y, **kwargs)
    
    def _on_requested_spawn(
        self,
        enemy_type: str,
        x: float,
        y: float,
        patrol_left: float = 0.0,
        patrol_right: float = 0.0,
        **kwargs
    ) -> None:
        """Handle stage/boss spawn requests emitted through the event system."""
        if isinstance(enemy_type, str):
            try:
                enemy_type_enum = EnemyType[enemy_type]
            except KeyError:
                logger.error(f"Unknown requested enemy type: {enemy_type}")
                return
        else:
            enemy_type_enum = enemy_type
        self.spawn_enemy(
            enemy_type_enum,
            x,
            y,
            patrol_left=patrol_left,
            patrol_right=patrol_right,
            **kwargs,
        )
    
    def clear_all(self) -> None:
        """Clear all enemies (e.g., bomb activated)."""
        count = len(self._enemies)
        for enemy in self._enemies[:]:
            enemy.is_alive = False
            enemy.is_active = False
        self._enemies.clear()
        self._spawn_queue.clear()
        
        logger.info(f"All enemies cleared ({count} removed)")
    
    def get_enemies_in_range(
        self,
        x: float,
        y: float,
        radius: float
    ) -> List[EnemyBase]:
        """
        Get all enemies within a radius of a point.
        
        Args:
            x, y: Center point
            radius: Search radius
            
        Returns:
            List of enemies in range
        """
        import math
        result = []
        for enemy in self._enemies:
            if not enemy.is_alive:
                continue
            ex, ey = enemy.get_center()
            dist = math.sqrt((x - ex)**2 + (y - ey)**2)
            if dist <= radius:
                result.append(enemy)
        return result
    
    def get_enemies_on_screen(self) -> List[EnemyBase]:
        """Get all enemies currently visible on screen."""
        return [
            e for e in self._enemies
            if e.is_alive and 0 <= e.x <= self._screen_width
        ]
    
    def get_active_count(self) -> int:
        """Get total number of enemies (alive + dead still animating)."""
        return len(self._enemies)
    
    def get_alive_count(self) -> int:
        """Get number of alive enemies."""
        return sum(1 for e in self._enemies if e.is_alive)
    
    def get_all_enemies(self) -> List[EnemyBase]:
        """Get all enemies (read-only)."""
        return self._enemies.copy()
    
    def is_wave_complete(self) -> bool:
        """Check if all waves have been cleared."""
        return self._all_waves_complete
    
    def reset(self) -> None:
        """Reset spawner for new game/stage."""
        self.clear_all()
        self._current_wave = 0
        self._total_waves = 0
        self._all_waves_complete = False
        logger.debug("EnemySpawner reset")
    
    def get_stats(self) -> dict:
        """Get spawner statistics."""
        return {
            "active_enemies": self.get_active_count(),
            "alive_enemies": self.get_alive_count(),
            "queued_spawns": len(self._spawn_queue),
            "current_wave": self._current_wave,
            "total_waves": self._total_waves,
            "all_cleared": self._all_waves_complete,
        }