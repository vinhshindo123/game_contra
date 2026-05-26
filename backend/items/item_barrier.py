"""
Barrier Item (B) for CONTRA: HỒNG THỦY KÝ SINH.
Grants temporary invincibility shield.
"""

import logging

from backend.items.item_base import ItemBase

logger = logging.getLogger(__name__)


class ItemBarrier(ItemBase):
    """
    Barrier Shield Item (Symbol: B).
    
    When collected, activates a protective barrier on the player.
    The barrier absorbs ONE hit of any damage, then disappears.
    Does not stack (cannot have 2 barriers at once).
    
    Visual: Silver metal capsule with blue shield glow.
    """
    
    def __init__(self, x: float = 0.0, y: float = 0.0) -> None:
        super().__init__(
            x=x,
            y=y,
            width=32,
            height=32,
            item_type="barrier",
            item_name="Giáp Năng Lượng",
            symbol="B",
            lifetime=18.0,  # Longer lifetime
            is_rare=False,
            collect_radius=42.0,
        )
        self.rare_glow_color = "#4488FF"  # Blue glow
        
        logger.info(f"Barrier item spawned at ({x:.0f}, {y:.0f})")
    
    def on_pickup(self, player: object) -> str:
        """
        Activate barrier shield on player.
        
        Args:
            player: The Player instance
            
        Returns:
            Description of the effect
        """
        if not hasattr(player, 'has_barrier'):
            logger.error("Player does not have has_barrier attribute")
            return "ERROR: Cannot activate barrier"
        
        if player.has_barrier:
            result = "Giáp Năng Lượng - Đã có sẵn giáp!"
            logger.debug("Player already has a barrier")
        else:
            player.has_barrier = True
            result = "Giáp Năng Lượng - Chặn 1 đòn đánh!"
            logger.info("Barrier activated on player")
        
        self.is_active = False
        
        self._event_system.emit(
            "ITEM_PICKED_UP",
            item_type="barrier",
            symbol="B",
            player_has_barrier=player.has_barrier,
        )
        
        return result