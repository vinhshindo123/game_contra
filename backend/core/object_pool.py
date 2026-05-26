"""
Object Pool for CONTRA: HỒNG THỦY KÝ SINH.
Reuses objects (bullets, particles, enemies) to avoid garbage collection spikes.
"""

from collections import deque
from typing import Any, Callable, Generic, List, Optional, TypeVar
import logging

logger = logging.getLogger(__name__)

T = TypeVar('T')


class ObjectPool(Generic[T]):
    """
    Generic object pool for reusing game objects.
    
    Type parameter T is the type of object being pooled.
    
    Usage:
        bullet_pool = ObjectPool(
            factory=lambda: Bullet(),
            reset_func=lambda b: b.reset(),
            initial_size=50,
            max_size=200
        )
        bullet = bullet_pool.get()
        bullet_pool.release(bullet)
    """
    
    def __init__(
        self,
        factory: Callable[[], T],
        reset_func: Optional[Callable[[T], None]] = None,
        initial_size: int = 20,
        max_size: int = 100,
        name: str = "ObjectPool"
    ) -> None:
        """
        Initialize the object pool.
        
        Args:
            factory: Function that creates a new object
            reset_func: Function called when object is returned to pool
            initial_size: Number of objects to pre-create
            max_size: Maximum pool size (extra objects are discarded on release)
            name: Pool name for logging
        """
        self._factory = factory
        self._reset_func = reset_func
        self._max_size = max_size
        self._name = name
        
        # Active objects (currently in use)
        self._active: List[T] = []
        # Inactive objects (available for reuse)
        self._inactive: deque = deque()
        # Total created
        self._total_created: int = 0
        
        # Pre-populate pool
        for _ in range(initial_size):
            obj = self._create_new()
            self._inactive.append(obj)
        
        logger.info(
            f"Pool '{name}': created with {initial_size} objects "
            f"(max: {max_size})"
        )
    
    def _create_new(self) -> T:
        """Internal: create a new object via factory."""
        obj = self._factory()
        self._total_created += 1
        return obj
    
    def get(self) -> T:
        """
        Get an object from the pool (creates new if empty).
        
        Returns:
            An object of type T, ready to use
        """
        if self._inactive:
            obj = self._inactive.pop()
        else:
            if len(self._active) >= self._max_size:
                logger.warning(
                    f"Pool '{self._name}': reached max size {self._max_size}, "
                    f"creating extra object"
                )
            obj = self._create_new()
        
        self._active.append(obj)
        logger.debug(
            f"Pool '{self._name}': get → active={len(self._active)}, "
            f"available={len(self._inactive)}"
        )
        return obj
    
    def get_batch(self, count: int) -> List[T]:
        """
        Get multiple objects from the pool.
        
        Args:
            count: Number of objects to get
            
        Returns:
            List of objects
        """
        return [self.get() for _ in range(count)]
    
    def release(self, obj: T) -> None:
        """
        Return an object to the pool.
        
        Args:
            obj: The object to return
        """
        if obj in self._active:
            self._active.remove(obj)
            
            # Reset if function provided
            if self._reset_func:
                try:
                    self._reset_func(obj)
                except Exception as e:
                    logger.error(f"Pool '{self._name}': reset error: {e}")
            
            # Only keep if under max size
            if len(self._inactive) < self._max_size:
                self._inactive.append(obj)
            else:
                logger.debug(
                    f"Pool '{self._name}': discarding object (pool full)"
                )
            
            logger.debug(
                f"Pool '{self._name}': release → active={len(self._active)}, "
                f"available={len(self._inactive)}"
            )
        else:
            logger.warning(
                f"Pool '{self._name}': tried to release object not in active list"
            )
    
    def release_all(self, objects: List[T]) -> None:
        """
        Return multiple objects to the pool.
        
        Args:
            objects: List of objects to release
        """
        for obj in objects:
            self.release(obj)
    
    @property
    def active_count(self) -> int:
        """Number of objects currently in use."""
        return len(self._active)
    
    @property
    def inactive_count(self) -> int:
        """Number of objects available in pool."""
        return len(self._inactive)
    
    @property
    def total_created(self) -> int:
        """Total number of objects created (including discarded)."""
        return self._total_created
    
    @property
    def is_empty(self) -> bool:
        """True if pool has no available objects."""
        return len(self._inactive) == 0
    
    def get_active_objects(self) -> List[T]:
        """Get list of all active objects (read-only)."""
        return self._active.copy()
    
    def clear(self) -> None:
        """Clear all objects from the pool."""
        self._active.clear()
        self._inactive.clear()
        logger.info(f"Pool '{self._name}': cleared")
    
    def trim(self, target_size: int = None) -> None:
        """
        Trim the inactive pool to a target size.
        
        Args:
            target_size: Desired inactive pool size (default: initial_size)
        """
        if target_size is None:
            target_size = max(10, self._total_created // 4)
        
        while len(self._inactive) > target_size:
            self._inactive.pop()
        
        logger.info(
            f"Pool '{self._name}': trimmed to {len(self._inactive)} inactive"
        )
    
    def get_stats(self) -> dict:
        """Get pool statistics for debugging."""
        return {
            "name": self._name,
            "active": len(self._active),
            "inactive": len(self._inactive),
            "total_created": self._total_created,
            "max_size": self._max_size,
        }
    
    def __repr__(self) -> str:
        return (
            f"ObjectPool(name={self._name}, "
            f"active={len(self._active)}, "
            f"available={len(self._inactive)})"
        )