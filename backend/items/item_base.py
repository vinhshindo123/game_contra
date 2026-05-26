"""
Abstract Base Class for all Items in CONTRA: HỒNG THỦY KÝ SINH.
Floating power-up capsules that the player collects.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional, Tuple
import logging

from backend.core.event_system import EventSystem, GameEvent

logger = logging.getLogger(__name__)


@dataclass
class ItemBase(ABC):
    """
    Abstract base class for all collectible items.
    
    Items float in place (with gentle bobbing animation) and are
    automatically collected when the player touches them.
    
    Attributes:
        x, y: Position (center of item)
        width, height: Item dimensions
        item_type: String identifier (M, S, L, F, X, R, B, C)
        item_name: Display name
        symbol: Display letter
        lifetime: Seconds before item disappears
        is_active: Whether item can be collected
        bob_offset: Current bobbing animation offset
        bob_timer: Timer for bobbing animation
        bob_amplitude: How much the item bobs up and down
        bob_frequency: Speed of bobbing
        glow_pulse: Pulsing glow effect value (0-1)
        is_rare: Whether this is a rare item (special glow)
    """
    
    # Position
    x: float = 0.0
    y: float = 0.0
    width: int = 32
    height: int = 32
    
    # Identity
    item_type: str = ""
    item_name: str = "Unknown Item"
    symbol: str = "?"
    
    # Lifetime
    lifetime: float = 15.0  # Seconds before disappearing
    max_lifetime: float = 15.0
    is_active: bool = True
    
    # Animation
    bob_offset: float = 0.0
    bob_timer: float = 0.0
    bob_amplitude: float = 5.0
    bob_frequency: float = 3.0
    glow_pulse: float = 0.0
    glow_timer: float = 0.0
    
    # Rarity
    is_rare: bool = False
    rare_glow_color: str = "#FFD700"  # Gold for rare items
    
    # Collection
    collect_radius: float = 40.0  # Auto-collect range
    _event_system: EventSystem = field(default_factory=EventSystem, repr=False)
    
    def __post_init__(self) -> None:
        """Initialize after creation."""
        self.max_lifetime = self.lifetime
        logger.debug(f"Item spawned: {self.item_name} ({self.symbol}) at ({self.x:.0f}, {self.y:.0f})")
        self._event_system.emit(
            GameEvent.ITEM_SPAWNED,
            item_type=self.item_type,
            symbol=self.symbol,
            x=self.x,
            y=self.y,
            is_rare=self.is_rare
        )
    
    @abstractmethod
    def on_pickup(self, player: object) -> str:
        """
        Apply the item's effect when collected by a player.
        
        Args:
            player: The Player instance that collected the item
            
        Returns:
            Description of what happened (for UI feedback)
        """
        pass
    
    def update(self, delta_time: float) -> None:
        """
        Update item animation and lifetime.
        
        Args:
            delta_time: Time since last frame in seconds
        """
        if not self.is_active:
            return
        
        # Reduce lifetime
        self.lifetime -= delta_time
        if self.lifetime <= 0:
            self._expire()
            return
        
        # Warning flash when about to expire
        if self.lifetime < 3.0:
            self.is_active = int(self.lifetime * 10) % 2 == 0  # Flash every 0.1s
        
        # Bobbing animation
        import math
        self.bob_timer += delta_time
        self.bob_offset = math.sin(self.bob_timer * self.bob_frequency) * self.bob_amplitude
        
        # Glow pulse
        self.glow_timer += delta_time
        self.glow_pulse = (math.sin(self.glow_timer * 2.0) + 1) / 2  # 0 to 1
    
    def _expire(self) -> None:
        """Handle item expiration (disappears without being collected)."""
        self.is_active = False
        logger.debug(f"Item expired: {self.item_name} at ({self.x:.0f}, {self.y:.0f})")
        self._event_system.emit(
            GameEvent.ITEM_EXPIRED,
            item_type=self.item_type,
            x=self.x,
            y=self.y
        )
    
    def can_be_collected(self) -> bool:
        """Check if item can still be collected."""
        return self.is_active and self.lifetime > 0
    
    def distance_to(self, px: float, py: float) -> float:
        """
        Calculate distance from item center to a point.
        
        Args:
            px, py: Point coordinates
            
        Returns:
            Distance in pixels
        """
        import math
        cx = self.x
        cy = self.y + self.bob_offset
        return math.sqrt((px - cx)**2 + (py - cy)**2)
    
    def can_collect(self, player_x: float, player_y: float) -> bool:
        """
        Check if player is close enough to collect this item.
        
        Args:
            player_x, player_y: Player center position
            
        Returns:
            True if player can collect this item
        """
        if not self.can_be_collected():
            return False
        return self.distance_to(player_x, player_y) <= self.collect_radius
    
    def get_position(self) -> Tuple[float, float]:
        """Get current position including bob offset."""
        return (self.x, self.y + self.bob_offset)
    
    def get_display_position(self) -> Tuple[float, float]:
        """Get position for rendering (center of sprite)."""
        return (
            self.x - self.width / 2,
            self.y + self.bob_offset - self.height / 2
        )
    
    def get_lifetime_percentage(self) -> float:
        """Get remaining lifetime as percentage (1.0 = full, 0.0 = expired)."""
        return max(0.0, self.lifetime / self.max_lifetime)
    
    def get_sprite_key(self) -> str:
        """Get the sprite key for rendering."""
        return f"item_{self.symbol.lower()}"
    
    def to_dict(self) -> dict:
        return {
            "type": self.item_type,
            "name": self.item_name,
            "symbol": self.symbol,
            "x": round(self.x, 1),
            "y": round(self.y + self.bob_offset, 1),
            "width": self.width,           
            "height": self.height,         
            "lifetime": round(self.lifetime, 1),
            "is_rare": self.is_rare,
            "can_collect": self.can_be_collected(),
            "glow_pulse": round(self.glow_pulse, 2),
            "sprite_key": self.get_sprite_key(),
        }