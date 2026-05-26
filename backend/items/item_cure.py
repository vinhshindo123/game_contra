"""
Cure Item (C) for CONTRA: HỒNG THỦY KÝ SINH.
EXTREMELY RARE item that reduces parasite infection by 40%.
"""

import logging

from backend.items.item_base import ItemBase
from backend.config import INFECTION_CURE_AMOUNT

logger = logging.getLogger(__name__)


class ItemCure(ItemBase):
    """
    Cure Item / Ống Giải Độc (Symbol: C).
    
    EXTREMELY RARE - Only 0.5% drop rate from normal enemies!
    Higher chance from bosses (2-15%).
    
    When collected:
    - Reduces parasite infection by 40%
    - Clears all active infection effects temporarily
    - Green healing glow on player
    - Calming sound effect
    
    This is the ONLY way to reliably reduce infection in the game
    (besides the Calm gesture which only reduces 5%).
    """
    
    def __init__(self, x: float = 0.0, y: float = 0.0) -> None:
        super().__init__(
            x=x,
            y=y,
            width=36,  # Slightly larger than normal items
            height=36,
            item_type="cure",
            item_name="Ống Giải Độc",
            symbol="C",
            lifetime=20.0,  # Longest lifetime - very valuable!
            is_rare=True,  # EXTREMELY RARE
            collect_radius=55.0,  # Larger auto-collect range
        )
        
        # Special visual properties
        self.rare_glow_color = "#00FF88"  # Green healing glow
        self.bob_amplitude = 8.0  # More pronounced bobbing
        self.bob_frequency = 2.5
        self.glow_pulse = 1.0  # Always glowing
        
        # Sparkle effect
        self._sparkle_timer: float = 0.0
        self._sparkle_interval: float = 0.5
        
        logger.info(f"CURE ITEM spawned at ({x:.0f}, {y:.0f}) - EXTREMELY RARE!")
    
    def update(self, delta_time: float) -> None:
        """Update with sparkle effects."""
        super().update(delta_time)
        
        # Sparkle particles (visual only, handled by renderer)
        self._sparkle_timer += delta_time
        if self._sparkle_timer >= self._sparkle_interval:
            self._sparkle_timer = 0.0
            self._event_system.emit(
                "REQUEST_PARTICLE_EFFECT",
                effect_type="green_sparkle",
                x=self.x,
                y=self.y + self.bob_offset,
                count=3,
            )
    
    def on_pickup(self, player: object) -> str:
        """
        Apply cure effect to player - reduces infection by 40%.
        
        Args:
            player: The Player instance
            
        Returns:
            Description of the healing effect
        """
        if not hasattr(player, 'reduce_infection') or not hasattr(player, 'infection'):
            logger.error("Player does not have infection system")
            return "ERROR: Cannot apply cure"
        
        old_infection = player.infection
        player.reduce_infection(INFECTION_CURE_AMOUNT)
        new_infection = player.infection
        
        healed_amount = old_infection - new_infection
        
        if healed_amount > 0:
            result = f"Ống Giải Độc! -{healed_amount:.0f}% nhiễm khuẩn! (Còn {new_infection:.0f}%)"
            logger.info(
                f"CURE USED! Infection: {old_infection:.0f}% → {new_infection:.0f}% "
                f"(-{healed_amount:.0f}%)"
            )
        else:
            result = "Ống Giải Độc - Đã sạch khuẩn!"
            logger.info("Cure used but player was already clean!")
        
        self.is_active = False
        
        # Emit special cure event
        self._event_system.emit(
            "ITEM_CURE_USED",
            old_infection=old_infection,
            new_infection=new_infection,
            healed_amount=healed_amount,
        )
        
        self._event_system.emit(
            "ITEM_PICKED_UP",
            item_type="cure",
            symbol="C",
        )
        
        # Request healing visual effect
        self._event_system.emit(
            "REQUEST_SCREEN_EFFECT",
            effect_type="heal_flash",
            color="#00FF88",
            duration=0.5,
        )
        
        return result