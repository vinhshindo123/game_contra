"""
Sprite Renderer for CONTRA: HỒNG THỦY KÝ SINH.
Handles drawing sprites, sprite sheets, and visual effects.
"""

import logging
from typing import Dict, List, Optional, Tuple

from backend.config import (
    VIRTUAL_WIDTH,
    VIRTUAL_HEIGHT,
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
    SCREEN_SCALE,
)

logger = logging.getLogger(__name__)


class SpriteRenderer:
    """
    Renders sprites and sprite sheets onto a canvas.
    
    Features:
    - Single sprite rendering
    - Sprite sheet animation frame extraction
    - Pixel-perfect scaling (nearest neighbor)
    - Flip horizontal
    - Rotation
    - Alpha/opacity control
    - Tint/color overlay
    - Screen shake offset support
    
    Coordinate system:
    - Game uses virtual resolution (426x240)
    - Sprites are rendered at virtual coordinates
    - Final output scaled to screen resolution (1280x720)
    
    All positions are in virtual coordinates unless specified.
    """
    
    def __init__(self) -> None:
        # Render state
        self._draw_calls: List[dict] = []
        self._screen_shake_offset: Tuple[float, float] = (0.0, 0.0)
        self._global_alpha: float = 1.0
        self._global_tint: Optional[str] = None
        
        logger.info("SpriteRenderer initialized")
    
    # ==================== DRAWING METHODS ====================
    
    def draw_sprite(
        self,
        sprite_key: str,
        x: float,
        y: float,
        width: Optional[int] = None,
        height: Optional[int] = None,
        flip_x: bool = False,
        flip_y: bool = False,
        rotation: float = 0.0,
        alpha: float = 1.0,
        tint: Optional[str] = None,
        scale_x: float = 1.0,
        scale_y: float = 1.0,
        z_index: int = 0,
    ) -> None:
        """
        Draw a single sprite.
        
        Args:
            sprite_key: Asset key (from manifest or SPRITE_PATHS)
            x, y: Position in virtual coordinates (top-left)
            width, height: Override sprite size (uses default if None)
            flip_x: Flip horizontally
            flip_y: Flip vertically
            rotation: Rotation in degrees
            alpha: Opacity (0-1)
            tint: Color tint hex (e.g., '#ff0000' for red overlay)
            scale_x, scale_y: Scale multipliers
            z_index: Draw order (lower = background, higher = foreground)
        """
        draw_call = {
            "type": "sprite",
            "key": sprite_key,
            "x": x + self._screen_shake_offset[0],
            "y": y + self._screen_shake_offset[1],
            "width": width,
            "height": height,
            "flip_x": flip_x,
            "flip_y": flip_y,
            "rotation": rotation,
            "alpha": alpha * self._global_alpha,
            "tint": tint or self._global_tint,
            "scale_x": scale_x,
            "scale_y": scale_y,
            "z_index": z_index,
        }
        self._draw_calls.append(draw_call)
    
    def draw_sprite_sheet(
        self,
        sprite_key: str,
        frame_index: int,
        frame_width: int,
        frame_height: int,
        total_frames: int,
        x: float,
        y: float,
        flip_x: bool = False,
        flip_y: bool = False,
        rotation: float = 0.0,
        alpha: float = 1.0,
        tint: Optional[str] = None,
        scale_x: float = 1.0,
        scale_y: float = 1.0,
        z_index: int = 0,
    ) -> None:
        """
        Draw a specific frame from a sprite sheet.
        
        Args:
            sprite_key: Asset key for the sprite sheet
            frame_index: Which frame to draw (0-based)
            frame_width: Width of a single frame
            frame_height: Height of a single frame
            total_frames: Total frames in the sheet
            x, y: Position in virtual coordinates
            flip_x, flip_y: Flip axes
            rotation: Rotation in degrees
            alpha: Opacity (0-1)
            tint: Color tint hex
            scale_x, scale_y: Scale multipliers
            z_index: Draw order
        """
        # Calculate source rectangle (which part of sprite sheet to draw)
        frame_index = frame_index % total_frames
        source_x = frame_index * frame_width
        source_y = 0
        
        draw_call = {
            "type": "sprite_sheet",
            "key": sprite_key,
            "frame_index": frame_index,
            "source_x": source_x,
            "source_y": source_y,
            "source_width": frame_width,
            "source_height": frame_height,
            "x": x + self._screen_shake_offset[0],
            "y": y + self._screen_shake_offset[1],
            "width": frame_width,
            "height": frame_height,
            "flip_x": flip_x,
            "flip_y": flip_y,
            "rotation": rotation,
            "alpha": alpha * self._global_alpha,
            "tint": tint or self._global_tint,
            "scale_x": scale_x,
            "scale_y": scale_y,
            "z_index": z_index,
        }
        self._draw_calls.append(draw_call)
    
    def draw_rectangle(
        self,
        x: float,
        y: float,
        width: float,
        height: float,
        color: str = "#ffffff",
        alpha: float = 1.0,
        filled: bool = True,
        z_index: int = 0,
    ) -> None:
        """
        Draw a colored rectangle.
        
        Args:
            x, y: Position in virtual coordinates
            width, height: Rectangle dimensions
            color: Fill/stroke color (hex)
            alpha: Opacity (0-1)
            filled: If True, filled rectangle; if False, outline only
            z_index: Draw order
        """
        draw_call = {
            "type": "rectangle",
            "x": x + self._screen_shake_offset[0],
            "y": y + self._screen_shake_offset[1],
            "width": width,
            "height": height,
            "color": color,
            "alpha": alpha * self._global_alpha,
            "filled": filled,
            "z_index": z_index,
        }
        self._draw_calls.append(draw_call)
    
    def draw_text(
        self,
        text: str,
        x: float,
        y: float,
        font_key: str = "pixel",
        font_size: int = 16,
        color: str = "#ffffff",
        alpha: float = 1.0,
        align: str = "left",
        z_index: int = 100,
    ) -> None:
        """
        Draw text.
        
        Args:
            text: Text to render
            x, y: Position
            font_key: Font identifier
            font_size: Font size in pixels
            color: Text color (hex)
            alpha: Opacity
            align: 'left', 'center', or 'right'
            z_index: Draw order
        """
        draw_call = {
            "type": "text",
            "text": text,
            "x": x + self._screen_shake_offset[0],
            "y": y + self._screen_shake_offset[1],
            "font": font_key,
            "font_size": font_size,
            "color": color,
            "alpha": alpha * self._global_alpha,
            "align": align,
            "z_index": z_index,
        }
        self._draw_calls.append(draw_call)
    
    def draw_particle(
        self,
        x: float,
        y: float,
        size: float,
        color: str,
        alpha: float = 1.0,
        z_index: int = 50,
    ) -> None:
        """
        Draw a small particle (for blood, sparks, etc.).
        
        Args:
            x, y: Particle position
            size: Particle radius
            color: Particle color
            alpha: Opacity
            z_index: Draw order
        """
        draw_call = {
            "type": "particle",
            "x": x + self._screen_shake_offset[0],
            "y": y + self._screen_shake_offset[1],
            "size": size,
            "color": color,
            "alpha": alpha * self._global_alpha,
            "z_index": z_index,
        }
        self._draw_calls.append(draw_call)
    
    # ==================== SCREEN EFFECTS ====================
    
    def set_screen_shake(self, offset_x: float, offset_y: float) -> None:
        """
        Set screen shake offset (all subsequent draws will be offset).
        
        Args:
            offset_x, offset_y: Shake offset in pixels
        """
        self._screen_shake_offset = (offset_x, offset_y)
    
    def clear_screen_shake(self) -> None:
        """Clear screen shake offset."""
        self._screen_shake_offset = (0.0, 0.0)
    
    def set_global_alpha(self, alpha: float) -> None:
        """Set global alpha multiplier for all draws."""
        self._global_alpha = max(0.0, min(1.0, alpha))
    
    def set_global_tint(self, tint: Optional[str]) -> None:
        """Set global color tint for all draws."""
        self._global_tint = tint
    
    # ==================== RENDER FRAME ====================
    
    def begin_frame(self) -> None:
        """Begin a new render frame (clears draw calls)."""
        self._draw_calls.clear()
    
    def end_frame(self) -> List[dict]:
        """
        End the render frame and return sorted draw calls.
        
        Returns:
            List of draw calls sorted by z_index
        """
        # Sort by z_index
        self._draw_calls.sort(key=lambda dc: dc.get("z_index", 0))
        
        # Get result and clear for next frame
        result = self._draw_calls.copy()
        self._draw_calls.clear()
        
        return result
    
    def get_draw_calls(self) -> List[dict]:
        """Get current draw calls without clearing."""
        return sorted(self._draw_calls, key=lambda dc: dc.get("z_index", 0))
    
    # ==================== UTILITY ====================
    
    def world_to_screen(self, world_x: float, world_y: float) -> Tuple[float, float]:
        """
        Convert world coordinates to screen coordinates.
        
        Args:
            world_x, world_y: World position
            
        Returns:
            (screen_x, screen_y) tuple
        """
        screen_x = world_x * SCREEN_SCALE
        screen_y = world_y * SCREEN_SCALE
        return (screen_x, screen_y)
    
    def screen_to_world(self, screen_x: float, screen_y: float) -> Tuple[float, float]:
        """
        Convert screen coordinates to world coordinates.
        
        Args:
            screen_x, screen_y: Screen position
            
        Returns:
            (world_x, world_y) tuple
        """
        world_x = screen_x / SCREEN_SCALE
        world_y = screen_y / SCREEN_SCALE
        return (world_x, world_y)
    
    def is_on_screen(
        self,
        x: float,
        y: float,
        width: float,
        height: float,
        camera_x: float = 0,
        camera_y: float = 0,
    ) -> bool:
        """
        Check if an object is visible on screen.
        
        Args:
            x, y: Object position
            width, height: Object dimensions
            camera_x, camera_y: Camera offset
            
        Returns:
            True if any part of the object is visible
        """
        screen_x = x - camera_x
        screen_y = y - camera_y
        
        return (
            screen_x + width > 0
            and screen_x < VIRTUAL_WIDTH
            and screen_y + height > 0
            and screen_y < VIRTUAL_HEIGHT
        )
    
    def reset(self) -> None:
        """Reset the renderer."""
        self._draw_calls.clear()
        self._screen_shake_offset = (0.0, 0.0)
        self._global_alpha = 1.0
        self._global_tint = None
        logger.debug("SpriteRenderer reset")