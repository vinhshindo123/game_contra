"""
Item Spawner for CONTRA: HỒNG THỦY KÝ SINH.
Manages item creation, tracking, and drop logic.
"""

from typing import Dict, List, Optional, Type
import logging
import random

from backend.config import (
    WeaponType,
    ItemType,
    ITEM_DROP_RATES,
    BOSS_DROP_TABLE,
)
from backend.core.event_system import EventSystem, GameEvent
from backend.items.item_base import ItemBase
from backend.items.item_weapon import ItemWeapon
from backend.items.item_barrier import ItemBarrier
from backend.items.item_cure import ItemCure

logger = logging.getLogger(__name__)


class ItemSpawner:
    """
    Manages all item spawning, tracking, and cleanup.
    
    Features:
    - Factory-based item creation
    - Drop table system with weighted probabilities
    - Boss guaranteed drops
    - Item cleanup (expired items)
    - Auto-collect detection
    
    Singleton pattern for global access.
    """
    
    _instance: Optional["ItemSpawner"] = None
    
    def __new__(cls) -> "ItemSpawner":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self) -> None:
        if self._initialized:
            return
        
        self._events = EventSystem()
        self._events.subscribe(GameEvent.ITEM_SPAWNED, self._on_item_spawned)
        
        # Active items on the field
        self._active_items: List[ItemBase] = []
        
        # Symbol to item class mapping
        self._symbol_map: Dict[str, tuple] = {
            "M": (ItemWeapon, WeaponType.MACHINE_GUN),
            "S": (ItemWeapon, WeaponType.SPREAD),
            "L": (ItemWeapon, WeaponType.LASER),
            "F": (ItemWeapon, WeaponType.FLAME),
            "X": (ItemWeapon, WeaponType.BOMB_LAUNCHER),
            "R": (ItemWeapon, WeaponType.RAPID_FIRE),
            "B": (ItemBarrier, None),
            "C": (ItemCure, None),
        }
        
        self._max_items: int = 20  # Max items on screen
        
        self._initialized = True
        logger.info("ItemSpawner initialized")

    def _on_item_spawned(self, **kwargs) -> None:
        item_symbol = kwargs.get("item_symbol", "")
        x = kwargs.get("x", 0)
        y = kwargs.get("y", 0)
        self.spawn_item(item_symbol, x, y)
        
    def spawn_item(
        self,
        item_symbol: str,
        x: float,
        y: float
    ) -> Optional[ItemBase]:
        """
        Spawn a specific item at the given position.
        
        Args:
            item_symbol: Item letter (M, S, L, F, X, R, B, C)
            x, y: Spawn position
            
        Returns:
            The spawned item, or None if failed
        """
        if len(self._active_items) >= self._max_items:
            # Remove oldest item
            oldest = self._active_items.pop(0)
            oldest.is_active = False
            logger.debug(f"Item cap reached, removed oldest: {oldest.symbol}")
        
        if item_symbol not in self._symbol_map:
            logger.error(f"Unknown item symbol: {item_symbol}")
            return None
        
        item_class, extra_arg = self._symbol_map[item_symbol]
        
        try:
            if extra_arg is not None:
                item = item_class(extra_arg, x=x, y=y)
            else:
                item = item_class(x=x, y=y)
            
            self._active_items.append(item)
            
            logger.debug(
                f"Item spawned: {item_symbol} ({item.item_name}) "
                f"at ({x:.0f}, {y:.0f}) [total: {len(self._active_items)}]"
            )
            
            return item
            
        except Exception as e:
            logger.error(f"Failed to spawn item {item_symbol}: {e}")
            return None
    
    def spawn_random_item(
        self,
        x: float,
        y: float,
        drop_rates: Optional[Dict[str, float]] = None
    ) -> Optional[ItemBase]:
        """
        Spawn a random item based on drop rates.
        
        Args:
            x, y: Spawn position
            drop_rates: Custom drop rates dict. Uses ITEM_DROP_RATES if None.
            
        Returns:
            The spawned item, or None if no item dropped
        """
        rates = drop_rates if drop_rates is not None else ITEM_DROP_RATES
        
        # Weighted random selection
        roll = random.random()
        cumulative = 0.0
        
        for symbol, rate in sorted(rates.items(), key=lambda x: x[1], reverse=True):
            cumulative += rate
            if roll <= cumulative:
                return self.spawn_item(symbol, x, y)
        
        return None  # No drop
    
    def spawn_boss_drops(
        self,
        stage_id: int,
        x: float,
        y: float
    ) -> List[ItemBase]:
        """
        Spawn boss drops for a specific stage.
        
        Args:
            stage_id: Stage number (1-5)
            x, y: Drop position
            
        Returns:
            List of spawned items
        """
        drops = BOSS_DROP_TABLE.get(stage_id, ["M"])
        spawned = []
        
        # Spread drops around the boss death position
        for i, symbol in enumerate(drops):
            offset_x = random.uniform(-80, 80)
            offset_y = random.uniform(-40, 40)
            
            item = self.spawn_item(symbol, x + offset_x, y + offset_y)
            if item:
                spawned.append(item)
                # Small delay between spawns for visual effect
                item.lifetime += i * 0.3
        
        logger.info(
            f"Boss stage {stage_id} drops: "
            f"{[s for s in drops]} ({len(spawned)} items)"
        )
        
        return spawned
    
    def spawn_from_enemy_death(
        self,
        enemy_type: str,
        x: float,
        y: float,
        is_boss: bool = False,
        stage_id: int = 0
    ) -> Optional[ItemBase]:
        """
        Handle item drop when an enemy dies.
        
        Args:
            enemy_type: Type of enemy killed
            x, y: Death position
            is_boss: Whether this was a boss kill
            stage_id: Stage number (for boss drops)
            
        Returns:
            Spawned item or None
        """
        if is_boss:
            items = self.spawn_boss_drops(stage_id, x, y)
            return items[0] if items else None
        
        # Normal enemy: use drop rates
        return self.spawn_random_item(x, y)
    
    def update(
        self,
        delta_time: float,
        player: Optional[object] = None
    ) -> None:
        """
        Update all active items and check for player collection.
        
        Args:
            delta_time: Time since last frame
            player: Player reference for auto-collect
        """
        for item in self._active_items[:]:
            # Update item
            item.update(delta_time)
            
            # Remove expired items
            if not item.is_active:
                self._active_items.remove(item)
                continue
            
            # Auto-collect if player is close
            if player and hasattr(player, 'get_center'):
                px, py = player.get_center()
                if item.can_collect(px, py):
                    result = item.on_pickup(player)
                    self._active_items.remove(item)
                    
                    logger.debug(f"Item collected: {item.symbol} - {result}")
    
    def clear_all(self) -> None:
        """Clear all active items (on stage change, bomb, etc.)."""
        count = len(self._active_items)
        for item in self._active_items:
            item.is_active = False
        self._active_items.clear()
        
        if count > 0:
            logger.info(f"Cleared {count} items")
    
    def get_active_items(self) -> List[ItemBase]:
        """Get all active items."""
        return [item for item in self._active_items if item.can_be_collected()]
    
    def get_items_near(
        self,
        x: float,
        y: float,
        radius: float = 100.0
    ) -> List[ItemBase]:
        """
        Get items within a radius of a point.
        
        Args:
            x, y: Center point
            radius: Search radius
            
        Returns:
            List of items in range
        """
        result = []
        for item in self._active_items:
            if item.can_be_collected() and item.distance_to(x, y) <= radius:
                result.append(item)
        return result
    
    def get_active_count(self) -> int:
        """Get number of active items."""
        return len(self._active_items)
    
    def get_rare_items_count(self) -> int:
        """Get number of rare items currently active."""
        return sum(1 for item in self._active_items if item.is_rare)
    
    def reset(self) -> None:
        """Reset spawner (new game, stage restart)."""
        self.clear_all()
        logger.debug("ItemSpawner reset")
    
    def get_stats(self) -> dict:
        """Get spawner statistics."""
        return {
            "active_items": self.get_active_count(),
            "rare_items": self.get_rare_items_count(),
            "items": [
                {"symbol": item.symbol, "name": item.item_name, "lifetime": item.lifetime}
                for item in self._active_items
            ],
        }