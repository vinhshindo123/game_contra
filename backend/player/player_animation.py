"""
Player Animation Controller for CONTRA: HỒNG THỦY KÝ SINH.
Manages animation state, frame timing, and sprite selection for the player.
"""

from typing import Dict, Optional, Tuple
import logging

from backend.config import (
    PlayerState,
    PlayerFacing,
    SPRITE_PATHS,
    SPRITE_FRAME_DATA,
)

logger = logging.getLogger(__name__)


class PlayerAnimation:
    """
    Controls player animation state and frame progression.
    
    Animation states:
    - idle: Standing still, breathing (4 frames, 5fps)
    - run: Running (6 frames, 10fps)
    - jump: Jumping/falling (2 frames, 8fps)
    - shoot: Firing weapon (3 frames, 12fps)
    - hurt: Taking damage (2 frames, 8fps)
    - death: Death sequence (6 frames, 10fps)
    - infected: Transformed state (4 frames, 6fps)
    
    Animation data is loaded from SPRITE_FRAME_DATA config.
    """
    
    # Animation names for each player state
    STATE_ANIMATION_MAP: Dict[PlayerState, str] = {
        PlayerState.IDLE: "idle",
        PlayerState.RUNNING: "run",
        PlayerState.JUMPING: "jump",
        PlayerState.FALLING: "jump",
        PlayerState.SHOOTING: "shoot",
        PlayerState.HURT: "hurt",
        PlayerState.DEAD: "death",
        PlayerState.TRANSFORMED: "infected",
        PlayerState.INVINCIBLE: "idle",  # Same as idle but with flash effect
    }
    
    def __init__(self) -> None:
        self.current_animation: str = "idle"
        self.current_frame: int = 0
        self.frame_timer: float = 0.0
        self.is_playing: bool = True
        self.loop: bool = True
        self._animation_finished: bool = False
        
        logger.info("PlayerAnimation initialized")
    
    def set_animation(
        self,
        animation_name: str,
        reset_frame: bool = True,
        loop: bool = True
    ) -> None:
        """
        Set the current animation.
        
        Args:
            animation_name: Key of the animation to play
            reset_frame: Whether to start from frame 0
            loop: Whether the animation loops
        """
        if animation_name != self.current_animation:
            self.current_animation = animation_name
            self.loop = loop
            self._animation_finished = False
            
            if reset_frame:
                self.current_frame = 0
                self.frame_timer = 0.0
            
            logger.debug(f"Animation changed to: {animation_name}")
    
    def update(self, delta_time: float) -> None:
        """
        Advance animation frame based on time.
        
        Args:
            delta_time: Time since last frame in seconds
        """
        if not self.is_playing:
            return
        
        frame_data = SPRITE_FRAME_DATA.get(
            f"player_{self.current_animation}",
            SPRITE_FRAME_DATA.get("player_idle", {"frames": 4, "fps": 5})
        )
        
        total_frames = frame_data.get("frames", 4)
        fps = frame_data.get("fps", 5)
        frame_duration = 1.0 / fps
        
        self.frame_timer += delta_time
        
        if self.frame_timer >= frame_duration:
            self.frame_timer -= frame_duration
            
            if self.current_frame < total_frames - 1:
                self.current_frame += 1
            else:
                if self.loop:
                    self.current_frame = 0
                else:
                    self._animation_finished = True
                    self.is_playing = False
    
    def play(self) -> None:
        """Resume animation playback."""
        self.is_playing = True
    
    def pause(self) -> None:
        """Pause animation at current frame."""
        self.is_playing = False
    
    def stop(self) -> None:
        """Stop animation and reset to frame 0."""
        self.is_playing = False
        self.current_frame = 0
        self.frame_timer = 0.0
    
    def reset(self) -> None:
        """Reset animation to idle."""
        self.current_animation = "idle"
        self.current_frame = 0
        self.frame_timer = 0.0
        self.is_playing = True
        self.loop = True
        self._animation_finished = False
    
    def is_animation_finished(self) -> bool:
        """Check if the current non-looping animation has finished."""
        return self._animation_finished
    
    def get_current_sprite_key(self) -> str:
        """Get the sprite key for the current animation frame."""
        return f"player_{self.current_animation}"
    
    def get_current_frame(self) -> int:
        """Get the current frame number."""
        return self.current_frame
    
    def get_sprite_path(self) -> str:
        """Get the file path for the current animation sprite sheet."""
        key = f"player_{self.current_animation}"
        return SPRITE_PATHS.get(key, SPRITE_PATHS.get("player_idle", ""))
    
    def get_frame_count(self) -> int:
        """Get total frames in current animation."""
        frame_data = SPRITE_FRAME_DATA.get(
            f"player_{self.current_animation}",
            {"frames": 4}
        )
        return frame_data.get("frames", 4)
    
    def get_frame_dimensions(self) -> Tuple[int, int]:
        """Get dimensions of a single frame."""
        frame_data = SPRITE_FRAME_DATA.get(
            f"player_{self.current_animation}",
            {"width": 64, "height": 64}
        )
        return (frame_data.get("width", 64), frame_data.get("height", 64))
    
    def get_fps(self) -> float:
        """Get the animation FPS."""
        frame_data = SPRITE_FRAME_DATA.get(
            f"player_{self.current_animation}",
            {"fps": 5}
        )
        return frame_data.get("fps", 5)
    
    def to_dict(self) -> dict:
        """Serialize animation state."""
        return {
            "animation": self.current_animation,
            "frame": self.current_frame,
            "total_frames": self.get_frame_count(),
            "is_playing": self.is_playing,
            "is_finished": self._animation_finished,
            "fps": self.get_fps(),
        }