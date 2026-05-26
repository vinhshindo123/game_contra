"""
Weapon Item for CONTRA: HỒNG THỦY KÝ SINH.
Collectible capsules that give the player new weapons.
"""

import logging
from typing import Optional

from backend.config import WeaponType, WEAPON_SYMBOLS
from backend.items.item_base import ItemBase
from backend.weapons.weapon_data import WeaponDatabase, WeaponData

logger = logging.getLogger(__name__)


class ItemWeapon(ItemBase):
    """
    Weapon power-up item.
    
    When collected, adds the corresponding weapon to the player's inventory.
    If player already has 2 weapons, replaces the current one.
    
    Types:
    - M: Machine Gun (common, rapid fire)
    - S: Spread Shot (uncommon, 5-bullet fan)
    - L: Laser (uncommon, piercing, increases infection)
    - F: Flame Thrower (uncommon, explosive fireballs)
    - X: Bomb Launcher (rare, huge explosions, increases infection rapidly)
    - R: Rapid Fire (modifier, doubles fire rate)
    """
    
    def __init__(
        self,
        weapon_type: WeaponType,
        x: float = 0.0,
        y: float = 0.0
    ) -> None:
        """
        Create a weapon item.
        
        Args:
            weapon_type: The weapon this item grants
            x, y: Spawn position
        """
        data: WeaponData = WeaponDatabase.get_weapon_data(weapon_type)
        
        # Determine rarity
        is_rare = weapon_type in [WeaponType.SPREAD, WeaponType.LASER, WeaponType.BOMB_LAUNCHER]
        is_very_rare = weapon_type == WeaponType.BOMB_LAUNCHER
        
        if is_very_rare:
            lifetime = 12.0  # Rare weapons last longer
            collect_radius = 50.0
        elif is_rare:
            lifetime = 15.0
            collect_radius = 45.0
        else:
            lifetime = 15.0
            collect_radius = 40.0
        
        super().__init__(
            x=x,
            y=y,
            width=32,
            height=32,
            item_type=f"weapon_{weapon_type.name}",
            item_name=data.name,
            symbol=data.symbol,
            lifetime=lifetime,
            is_rare=is_rare,
            collect_radius=collect_radius,
        )
        
        self.weapon_type: WeaponType = weapon_type
        self.weapon_data: WeaponData = data
        
        # Visual distinction
        if is_very_rare:
            self.rare_glow_color = "#FF4444"  # Red glow for extremely rare
            self.bob_amplitude = 7.0
        elif is_rare:
            self.rare_glow_color = "#FFD700"  # Gold glow for rare
            self.bob_amplitude = 6.0
        
        logger.info(
            f"WeaponItem created: {data.name} ({data.symbol}) "
            f"at ({x:.0f}, {y:.0f}) [rare={is_rare}]"
        )
    
    def on_pickup(self, player: object) -> str:
        """
        Give the weapon to the player.
        
        Args:
            player: The Player instance
            
        Returns:
            Description of what was equipped/replaced
        """
        if not hasattr(player, 'add_weapon'):
            logger.error("Player does not have add_weapon method")
            return "ERROR: Cannot equip weapon"
        
        # Check if player already has this weapon
        if self.weapon_type in player.weapons:
            player.add_weapon(self.weapon_type)
            result = f"Đã chuyển sang {self.item_name}"
        else:
            old_count = len(player.weapons)
            replaced = player.add_weapon(self.weapon_type)
            
            if replaced and replaced != WeaponType.DEFAULT:
                replaced_data = WeaponDatabase.get_weapon_data(replaced)
                result = f"{self.item_name} - Đã thay {replaced_data.name}"
            elif old_count < 2:
                result = f"Đã nhặt {self.item_name}!"
            else:
                result = f"{self.item_name} đã được trang bị!"
        
        logger.info(
            f"Player collected {self.symbol} ({self.item_name}). "
            f"Current weapons: {[w.name for w in player.weapons]}"
        )
        
        self.is_active = False
        
        self._event_system.emit(
            "ITEM_PICKED_UP",
            item_type=self.item_type,
            symbol=self.symbol,
            weapon_type=self.weapon_type.name,
            player_weapons=[w.name for w in player.weapons],
        )
        
        return result