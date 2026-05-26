"""
Music Player for CONTRA: HỒNG THỦY KÝ SINH.
Handles background music playback with fade and crossfade support.
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


class MusicPlayer:
    """
    Music player with fade in/out and crossfade capabilities.
    
    Simulates audio playback (actual implementation depends on platform).
    For web (Flask): Sends events to frontend JavaScript audio controller.
    For desktop: Uses pygame.mixer or similar.
    """

    def __init__(self) -> None:
        # Current track
        self._current_path: Optional[str] = None
        self._is_playing: bool = False
        self._volume: float = 0.6
        self._loop: bool = True

        # Fade
        self._fade_timer: float = 0.0
        self._fade_duration: float = 0.0
        self._fade_target_volume: float = 0.0
        self._fade_start_volume: float = 0.0
        self._is_fading: bool = False

        # Crossfade
        self._crossfade_active: bool = False
        self._crossfade_path: Optional[str] = None
        self._crossfade_timer: float = 0.0
        self._crossfade_duration: float = 0.0

        logger.info("MusicPlayer initialized (event-based)")

    def play(
        self,
        path: str,
        loop: bool = True,
        volume: float = 0.6,
        fade_in: float = 0.0,
    ) -> None:
        """
        Play a music track.

        Args:
            path: File path to audio
            loop: Whether to loop
            volume: Playback volume (0-1)
            fade_in: Fade in duration in seconds
        """
        self._current_path = path
        self._loop = loop
        self._is_playing = True

        if fade_in > 0:
            self._volume = 0.0
            self._start_fade(volume, fade_in)
        else:
            self._volume = volume

        logger.debug(f"Music play: {path} (loop={loop}, vol={volume:.2f}, fade={fade_in}s)")

    def stop(self, fade_out: float = 0.0) -> None:
        """
        Stop music playback.

        Args:
            fade_out: Fade out duration in seconds
        """
        if fade_out > 0 and self._is_playing:
            self._start_fade(0.0, fade_out)
            # Schedule stop after fade
            self._fade_stop_scheduled = True
        else:
            self._is_playing = False
            self._current_path = None
            self._volume = 0.0

        logger.debug(f"Music stop (fade_out={fade_out}s)")

    def pause(self) -> None:
        """Pause music."""
        self._is_playing = False
        logger.debug("Music paused")

    def resume(self) -> None:
        """Resume music."""
        if self._current_path:
            self._is_playing = True
            logger.debug("Music resumed")

    def crossfade(
        self,
        new_path: str,
        duration: float = 1.0,
        new_volume: float = 0.6,
    ) -> None:
        """
        Crossfade to a new track.

        Args:
            new_path: New track path
            duration: Crossfade duration
            new_volume: Volume for new track
        """
        self._crossfade_active = True
        self._crossfade_path = new_path
        self._crossfade_timer = duration
        self._crossfade_duration = duration

        # Fade out current
        self._start_fade(0.0, duration)
        self._fade_stop_scheduled = True

        logger.debug(f"Music crossfade to: {new_path} ({duration}s)")

    def set_volume(self, volume: float) -> None:
        """Set playback volume (0-1)."""
        self._volume = max(0.0, min(1.0, volume))

    def update(self, delta_time: float) -> dict:
        """
        Update fades and crossfades.

        Args:
            delta_time: Time since last frame

        Returns:
            Dict with current music state for frontend
        """
        # Update fade
        if self._is_fading:
            self._fade_timer -= delta_time
            if self._fade_timer <= 0:
                self._volume = self._fade_target_volume
                self._is_fading = False

                # Check if scheduled to stop after fade
                if hasattr(self, '_fade_stop_scheduled') and self._fade_stop_scheduled:
                    self._is_playing = False
                    self._current_path = None
                    self._fade_stop_scheduled = False
            else:
                progress = 1.0 - (self._fade_timer / self._fade_duration)
                self._volume = self._fade_start_volume + (self._fade_target_volume - self._fade_start_volume) * progress

        # Update crossfade
        if self._crossfade_active:
            self._crossfade_timer -= delta_time
            if self._crossfade_timer <= 0:
                # Start new track
                self.play(self._crossfade_path, loop=True, volume=self._volume)
                self._crossfade_active = False
                self._crossfade_path = None

        return self.get_state()

    def _start_fade(self, target_volume: float, duration: float) -> None:
        """Start a volume fade."""
        self._fade_timer = duration
        self._fade_duration = duration
        self._fade_start_volume = self._volume
        self._fade_target_volume = target_volume
        self._is_fading = True

    def get_state(self) -> dict:
        """Get current music state."""
        return {
            "is_playing": self._is_playing,
            "volume": round(self._volume, 2),
            "is_fading": self._is_fading,
            "crossfade_active": self._crossfade_active,
            "current_path": self._current_path,
        }

    def reset(self) -> None:
        """Reset music player."""
        self.stop(fade_out=0.1)
        self._crossfade_active = False
        self._is_fading = False
        logger.debug("MusicPlayer reset")