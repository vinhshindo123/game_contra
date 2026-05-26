"""
SFX Player for CONTRA: HỒNG THỦY KÝ SINH.
Handles sound effect playback with pooling and variation support.
"""

import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class SFXPlayer:
    """
    Sound effect player with pooling.
    
    Features:
    - Play one-shot SFX
    - Loop ambient sounds
    - Volume control
    - Pitch variation
    - Pool-based to limit concurrent sounds
    """

    def __init__(self, max_concurrent: int = 16) -> None:
        self._max_concurrent = max_concurrent
        self._volume: float = 0.8

        # Active sounds
        self._active_sounds: List[dict] = []
        self._loops: Dict[str, dict] = {}

        logger.info(f"SFXPlayer initialized (max concurrent={max_concurrent})")

    def play(
        self,
        path: str,
        volume: float = 0.7,
        pitch: float = 1.0,
        is_loop: bool = False,
        loop_id: Optional[str] = None,
    ) -> None:
        """
        Play a sound effect.

        Args:
            path: File path to audio
            volume: Playback volume (0-1)
            pitch: Pitch shift (0.5-2.0)
            is_loop: Whether this is a looping sound
            loop_id: Identifier for loop (if is_loop=True)
        """
        volume = max(0.0, min(1.0, volume * self._volume))

        if is_loop and loop_id:
            # Stop existing loop with same ID
            if loop_id in self._loops:
                self._loops[loop_id]["is_active"] = False

            self._loops[loop_id] = {
                "path": path,
                "volume": volume,
                "pitch": pitch,
                "is_active": True,
            }
            logger.debug(f"Loop started: {loop_id}")
            return

        # Check pool limit
        if len(self._active_sounds) >= self._max_concurrent:
            # Remove oldest sound
            oldest = self._active_sounds.pop(0)
            logger.debug("SFX pool full, removed oldest")

        sound = {
            "path": path,
            "volume": volume,
            "pitch": pitch,
            "timer": 0.0,  # Track playback time
        }
        self._active_sounds.append(sound)

        logger.debug(f"SFX play: {path} (vol={volume:.2f}, pitch={pitch:.2f})")

    def stop_loop(self, loop_id: str) -> None:
        """
        Stop a looping sound.

        Args:
            loop_id: The loop identifier to stop
        """
        if loop_id in self._loops:
            self._loops[loop_id]["is_active"] = False
            del self._loops[loop_id]
            logger.debug(f"Loop stopped: {loop_id}")

    def stop_all(self) -> None:
        """Stop all sounds."""
        self._active_sounds.clear()
        for loop_id in list(self._loops.keys()):
            self._loops[loop_id]["is_active"] = False
        self._loops.clear()
        logger.debug("All SFX stopped")

    def set_volume(self, volume: float) -> None:
        """Set global SFX volume (0-1)."""
        self._volume = max(0.0, min(1.0, volume))

    def update(self, delta_time: float) -> dict:
        """
        Update sound states and clean up finished sounds.

        Args:
            delta_time: Time since last frame

        Returns:
            Dict with current SFX state for frontend
        """
        # Update one-shot sounds
        for sound in self._active_sounds[:]:
            sound["timer"] += delta_time
            # Sounds auto-remove after 5 seconds (frontend handles actual duration)
            if sound["timer"] > 5.0:
                self._active_sounds.remove(sound)

        return self.get_state()

    def get_state(self) -> dict:
        """Get current SFX state."""
        return {
            "active_sounds": len(self._active_sounds),
            "active_loops": len(self._loops),
            "volume": round(self._volume, 2),
            "sounds": [
                {
                    "path": s["path"],
                    "volume": round(s["volume"], 2),
                    "pitch": round(s["pitch"], 2),
                }
                for s in self._active_sounds
            ],
            "loops": {
                loop_id: {
                    "path": l["path"],
                    "volume": round(l["volume"], 2),
                    "is_active": l["is_active"],
                }
                for loop_id, l in self._loops.items()
                if l["is_active"]
            },
        }

    def get_concurrent_count(self) -> int:
        """Get number of concurrently playing sounds."""
        return len(self._active_sounds)

    def get_loop_count(self) -> int:
        """Get number of active loops."""
        return len(self._loops)

    def reset(self) -> None:
        """Reset SFX player."""
        self.stop_all()
        logger.debug("SFXPlayer reset")