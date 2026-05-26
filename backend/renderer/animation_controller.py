"""
Animation Controller for CONTRA: HỒNG THỦY KÝ SINH.
Manages animation states, frame timing, and transitions.
"""

import logging
from typing import Dict, List, Optional, Tuple

from backend.config import SPRITE_FRAME_DATA

logger = logging.getLogger(__name__)


class AnimationController:
    """
    Controls sprite animations with frame timing and transitions.
    
    Features:
    - Multiple named animations
    - Frame timing (FPS per animation)
    - Looping and one-shot animations
    - Animation blending (crossfade between animations)
    - Animation events (callbacks on specific frames)
    - Ping-pong animations (forward then reverse)
    
    Usage:
        anim = AnimationController()
        anim.add_animation("idle", "player_idle", frame_count=4, fps=5)
        anim.add_animation("run", "player_run", frame_count=6, fps=10)
        anim.play("idle")
        anim.update(delta_time)
        current_frame = anim.get_current_frame()
    """
    
    def __init__(self, owner_name: str = "Unknown") -> None:
        self._owner_name = owner_name
        
        # Animation definitions
        self._animations: Dict[str, dict] = {}
        
        # Current animation
        self._current_animation: Optional[str] = None
        self._current_frame: int = 0
        self._frame_timer: float = 0.0
        self._is_playing: bool = True
        self._loop: bool = True
        self._ping_pong: bool = False
        self._ping_pong_forward: bool = True
        
        # Blending
        self._blend_from: Optional[str] = None
        self._blend_timer: float = 0.0
        self._blend_duration: float = 0.3
        self._blend_active: bool = False
        
        # Events
        self._frame_events: Dict[str, Dict[int, callable]] = {}
        
        logger.debug(f"AnimationController created for: {owner_name}")
    
    def add_animation(
        self,
        name: str,
        sprite_key: str,
        frame_count: int = 4,
        fps: float = 5.0,
        loop: bool = True,
        ping_pong: bool = False,
    ) -> None:
        """
        Add an animation definition.
        
        Args:
            name: Animation identifier
            sprite_key: Asset key for the sprite sheet
            frame_count: Number of frames
            fps: Frames per second
            loop: Whether to loop
            ping_pong: Play forward then reverse
        """
        self._animations[name] = {
            "sprite_key": sprite_key,
            "frame_count": frame_count,
            "fps": fps,
            "loop": loop,
            "ping_pong": ping_pong,
            "frame_duration": 1.0 / fps if fps > 0 else 0.2,
        }
        
        logger.debug(
            f"[{self._owner_name}] Added animation '{name}': "
            f"{frame_count} frames @ {fps}fps"
        )
    
    def play(
        self,
        name: str,
        loop: Optional[bool] = None,
        blend_time: float = 0.0,
        reset_frame: bool = True,
    ) -> None:
        """
        Play an animation.
        
        Args:
            name: Animation name to play
            loop: Override loop setting
            blend_time: Crossfade duration (seconds)
            reset_frame: Whether to start from frame 0
        """
        if name not in self._animations:
            logger.warning(f"Animation not found: {name}")
            return
        
        if name == self._current_animation and not reset_frame:
            return
        
        anim_data = self._animations[name]
        
        # Handle blending
        if blend_time > 0 and self._current_animation:
            self._blend_active = True
            self._blend_from = self._current_animation
            self._blend_timer = blend_time
            self._blend_duration = blend_time
        else:
            self._blend_active = False
            self._blend_from = None
        
        # Set new animation
        self._current_animation = name
        self._loop = loop if loop is not None else anim_data["loop"]
        self._ping_pong = anim_data["ping_pong"]
        self._ping_pong_forward = True
        
        if reset_frame:
            self._current_frame = 0
            self._frame_timer = 0.0
        
        self._is_playing = True
        
        logger.debug(f"[{self._owner_name}] Playing animation: {name}")
    
    def stop(self) -> None:
        """Stop animation at current frame."""
        self._is_playing = False
        logger.debug(f"[{self._owner_name}] Animation stopped")
    
    def resume(self) -> None:
        """Resume paused animation."""
        self._is_playing = True
        logger.debug(f"[{self._owner_name}] Animation resumed")
    
    def update(self, delta_time: float) -> None:
        """
        Advance animation frame.
        
        Args:
            delta_time: Time since last frame in seconds
        """
        if not self._is_playing or not self._current_animation:
            return
        
        # Update blend
        if self._blend_active:
            self._blend_timer -= delta_time
            if self._blend_timer <= 0:
                self._blend_active = False
                self._blend_from = None
        
        # Get current animation data
        anim_data = self._animations.get(self._current_animation)
        if not anim_data:
            return
        
        frame_duration = anim_data["frame_duration"]
        total_frames = anim_data["frame_count"]
        
        # Advance timer
        self._frame_timer += delta_time
        
        if self._frame_timer >= frame_duration:
            self._frame_timer -= frame_duration
            
            if self._ping_pong:
                # Ping-pong: forward then reverse
                if self._ping_pong_forward:
                    self._current_frame += 1
                    if self._current_frame >= total_frames - 1:
                        self._ping_pong_forward = False
                else:
                    self._current_frame -= 1
                    if self._current_frame <= 0:
                        if self._loop:
                            self._ping_pong_forward = True
                        else:
                            self._is_playing = False
            elif self._loop:
                # Loop: wrap around
                self._current_frame = (self._current_frame + 1) % total_frames
            else:
                # One-shot: play once then stop
                if self._current_frame < total_frames - 1:
                    self._current_frame += 1
                else:
                    self._is_playing = False
            
            # Check frame events
            self._check_frame_events()
    
    def _check_frame_events(self) -> None:
        """Check and trigger frame events for current animation."""
        if not self._current_animation:
            return
        
        events = self._frame_events.get(self._current_animation, {})
        callback = events.get(self._current_frame)
        if callback:
            try:
                callback()
            except Exception as e:
                logger.error(f"Frame event error: {e}")
    
    def add_frame_event(
        self,
        animation_name: str,
        frame: int,
        callback: callable,
    ) -> None:
        """
        Add a callback that triggers on a specific frame.
        
        Args:
            animation_name: Which animation
            frame: Frame number to trigger on
            callback: Function to call
        """
        if animation_name not in self._frame_events:
            self._frame_events[animation_name] = {}
        self._frame_events[animation_name][frame] = callback
    
    def get_current_animation(self) -> Optional[str]:
        """Get current animation name."""
        return self._current_animation
    
    def get_current_frame(self) -> int:
        """Get current frame number."""
        return self._current_frame
    
    def get_current_sprite_key(self) -> Optional[str]:
        """Get sprite key for current animation."""
        if not self._current_animation:
            return None
        return self._animations[self._current_animation].get("sprite_key")
    
    def get_frame_count(self) -> int:
        """Get total frames in current animation."""
        if not self._current_animation:
            return 0
        return self._animations[self._current_animation].get("frame_count", 0)
    
    def get_fps(self) -> float:
        """Get FPS of current animation."""
        if not self._current_animation:
            return 0.0
        return self._animations[self._current_animation].get("fps", 0.0)
    
    def get_frame_duration(self) -> float:
        """Get frame duration of current animation."""
        if not self._current_animation:
            return 0.0
        return self._animations[self._current_animation].get("frame_duration", 0.2)
    
    def is_playing(self) -> bool:
        """Check if animation is currently playing."""
        return self._is_playing
    
    def is_finished(self) -> bool:
        """Check if a one-shot animation has finished."""
        if self._loop:
            return False
        return not self._is_playing
    
    def get_progress(self) -> float:
        """
        Get animation progress (0-1).
        
        Returns:
            Progress from 0.0 (start) to 1.0 (end)
        """
        total = self.get_frame_count()
        if total <= 1:
            return 1.0
        return self._current_frame / (total - 1)
    
    def get_blend_state(self) -> dict:
        """Get current blend state for crossfade rendering."""
        return {
            "is_blending": self._blend_active,
            "blend_from": self._blend_from,
            "blend_progress": 1.0 - (self._blend_timer / self._blend_duration) if self._blend_active else 0.0,
        }
    
    def reset(self) -> None:
        """Reset animation controller."""
        self._current_animation = None
        self._current_frame = 0
        self._frame_timer = 0.0
        self._is_playing = True
        self._loop = True
        self._blend_active = False
        self._blend_from = None
        logger.debug(f"[{self._owner_name}] AnimationController reset")
    
    def get_state(self) -> dict:
        """Get current animation state."""
        return {
            "animation": self._current_animation,
            "frame": self._current_frame,
            "total_frames": self.get_frame_count(),
            "fps": self.get_fps(),
            "is_playing": self._is_playing,
            "is_finished": self.is_finished(),
            "progress": round(self.get_progress(), 3),
            "sprite_key": self.get_current_sprite_key(),
        }