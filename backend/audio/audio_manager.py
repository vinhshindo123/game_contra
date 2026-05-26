"""
Audio Manager for CONTRA: HỒNG THỦY KÝ SINH.
Singleton that coordinates all game audio: music, SFX, ambient, and horror sounds.
"""

import logging
from typing import Optional

from backend.config import (
    MASTER_VOLUME,
    MUSIC_VOLUME,
    SFX_VOLUME,
    AMBIENT_VOLUME,
)
from backend.core.event_system import EventSystem, GameEvent
from backend.audio.audio_data import AudioDatabase
from backend.audio.music_player import MusicPlayer
from backend.audio.sfx_player import SFXPlayer

logger = logging.getLogger(__name__)


class AudioManager:
    """
    Singleton audio manager coordinating all game audio.
    
    Features:
    - Music playback (play, stop, crossfade)
    - SFX playback (with pooling and variations)
    - Ambient loop management
    - Horror sound triggers
    - Volume control (master, music, sfx, ambient)
    - Auto-responses to game events
    
    Volume hierarchy:
    - Master volume (0-1) affects ALL audio
    - Music volume (0-1) affects only music tracks
    - SFX volume (0-1) affects SFX and horror sounds
    - Ambient volume (0-1) affects ambient loops
    """
    
    _instance: Optional["AudioManager"] = None

    def __new__(cls) -> "AudioManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return

        self._events = EventSystem()

        # Sub-players
        self._music_player = MusicPlayer()
        self._sfx_player = SFXPlayer()

        # Volume levels (0-1)
        self._master_volume: float = MASTER_VOLUME
        self._music_volume: float = MUSIC_VOLUME
        self._sfx_volume: float = SFX_VOLUME
        self._ambient_volume: float = AMBIENT_VOLUME

        # Current states
        self._current_music: Optional[str] = None
        self._current_ambient: Optional[str] = None
        self._is_muted: bool = False

        # Subscribe to game events for auto-audio
        self._subscribe_to_events()

        self._initialized = True
        logger.info("AudioManager initialized")

    def _subscribe_to_events(self) -> None:
        """Subscribe to game events for automatic audio responses."""
        # Music events
        self._events.subscribe(GameEvent.STAGE_STARTED, self._on_stage_started)
        self._events.subscribe(GameEvent.BOSS_ENCOUNTER_START, self._on_boss_encounter)
        self._events.subscribe(GameEvent.BOSS_DEFEATED, self._on_boss_defeated)
        self._events.subscribe(GameEvent.GAME_OVER, self._on_game_over)
        self._events.subscribe("ALL_STAGES_COMPLETED", self._on_game_win)
        self._events.subscribe("MUSIC_CHANGED", self._on_music_changed_request)

        # SFX events
        self._events.subscribe(GameEvent.WEAPON_FIRED, self._on_weapon_fired)
        self._events.subscribe(GameEvent.PLAYER_JUMPED, self._on_player_jumped)
        self._events.subscribe(GameEvent.PLAYER_HIT, self._on_player_hit)
        self._events.subscribe(GameEvent.PLAYER_DIED, self._on_player_died)
        self._events.subscribe(GameEvent.ENEMY_KILLED, self._on_enemy_killed)
        self._events.subscribe(GameEvent.ITEM_PICKED_UP, self._on_item_picked_up)
        self._events.subscribe(GameEvent.ITEM_CURE_USED, self._on_cure_used)
        self._events.subscribe(GameEvent.BOMB_ACTIVATED, self._on_bomb_activated)
        self._events.subscribe("BOSS_DAMAGED", self._on_boss_damaged)
        self._events.subscribe(GameEvent.BOSS_PHASE_CHANGED, self._on_boss_phase_changed)
        self._events.subscribe("SFX_PLAYED", self._on_sfx_request)

        # Horror events
        self._events.subscribe(GameEvent.JUMPSCARE_TRIGGERED, self._on_jumpscare)
        self._events.subscribe(GameEvent.HALLUCINATION_STARTED, self._on_hallucination_started)
        self._events.subscribe(GameEvent.HALLUCINATION_ENDED, self._on_hallucination_ended)
        self._events.subscribe(GameEvent.PARASITE_BUG_APPEARED, self._on_parasite_bug)
        self._events.subscribe(GameEvent.PARASITE_BUG_SHAKEN_OFF, self._on_bug_shaken_off)
        self._events.subscribe(GameEvent.INFECTION_STAGE_CHANGED, self._on_infection_changed)
        self._events.subscribe("REQUEST_HORROR_AUDIO", self._on_horror_audio_request)

        # Ambient events
        self._events.subscribe(GameEvent.STAGE_STARTED, self._on_stage_ambient)
        self._events.subscribe(GameEvent.STAGE_COMPLETED, self._on_stage_completed)

    # ==================== MUSIC ====================

    def play_music(self, track_key: str, fade_in: float = 0.5) -> None:
        """
        Play a music track.

        Args:
            track_key: Music track identifier (from AudioDatabase.MUSIC)
            fade_in: Fade in duration in seconds
        """
        track_data = AudioDatabase.get_music_track(track_key)
        if not track_data:
            logger.warning(f"Unknown music track: {track_key}")
            return

        volume = track_data.get("volume", 0.7) * self._music_volume * self._master_volume

        self._music_player.play(
            path=track_data["path"],
            loop=track_data.get("loop", True),
            volume=volume,
            fade_in=fade_in,
        )

        self._current_music = track_key
        logger.info(f"Music playing: {track_key}")

        self._events.emit(GameEvent.MUSIC_CHANGED, track_key=track_key)

    def stop_music(self, fade_out: float = 0.5) -> None:
        """Stop current music with fade out."""
        self._music_player.stop(fade_out=fade_out)
        self._current_music = None
        logger.debug("Music stopped")

        self._events.emit(GameEvent.MUSIC_STOPPED)

    def crossfade_music(self, new_track: str, duration: float = 1.0) -> None:
        """
        Crossfade from current music to a new track.

        Args:
            new_track: New music track key
            duration: Crossfade duration in seconds
        """
        self._music_player.crossfade(
            new_path=AudioDatabase.get_music_track(new_track).get("path", ""),
            duration=duration,
            new_volume=AudioDatabase.get_music_track(new_track).get("volume", 0.7)
            * self._music_volume
            * self._master_volume,
        )
        self._current_music = new_track
        logger.info(f"Music crossfading to: {new_track}")

    # ==================== SFX ====================

    def play_sfx(
        self,
        sfx_key: str,
        volume_override: Optional[float] = None,
        pitch_override: Optional[float] = None,
    ) -> None:
        """
        Play a sound effect.

        Args:
            sfx_key: SFX identifier (from AudioDatabase.SFX)
            volume_override: Override default volume (0-1)
            pitch_override: Override default pitch (0.5-2.0)
        """
        sfx_data = AudioDatabase.get_sfx(sfx_key)
        if not sfx_data:
            logger.debug(f"Unknown SFX: {sfx_key}")
            return

        volume = (volume_override or sfx_data.get("volume", 0.7)) * self._sfx_volume * self._master_volume

        import random
        pitch = pitch_override or random.uniform(*sfx_data.get("pitch_range", (0.95, 1.05)))

        self._sfx_player.play(
            path=sfx_data["path"],
            volume=volume,
            pitch=pitch,
        )

        self._events.emit(GameEvent.SFX_PLAYED, sfx_key=sfx_key)

    def play_horror_sound(self, sound_key: str, volume_override: Optional[float] = None) -> None:
        """
        Play a horror sound.

        Args:
            sound_key: Horror sound identifier (from AudioDatabase.HORROR)
            volume_override: Override default volume
        """
        sound_data = AudioDatabase.get_horror_sound(sound_key)
        if not sound_data:
            logger.debug(f"Unknown horror sound: {sound_key}")
            return

        volume = (volume_override or sound_data.get("volume", 0.5)) * self._sfx_volume * self._master_volume

        self._sfx_player.play(
            path=sound_data["path"],
            volume=volume,
            pitch=1.0,
            is_loop=sound_data.get("loop", False),
        )

        logger.debug(f"Horror sound: {sound_key}")

    def play_ambient(self, ambient_key: str) -> None:
        """
        Play an ambient loop.

        Args:
            ambient_key: Ambient identifier (from AudioDatabase.AMBIENT)
        """
        # Stop current ambient
        if self._current_ambient:
            self._sfx_player.stop_loop(self._current_ambient)

        ambient_data = AudioDatabase.get_ambient(ambient_key)
        if not ambient_data:
            logger.debug(f"Unknown ambient: {ambient_key}")
            return

        volume = ambient_data.get("volume", 0.3) * self._ambient_volume * self._master_volume

        self._sfx_player.play(
            path=ambient_data["path"],
            volume=volume,
            pitch=1.0,
            is_loop=True,
            loop_id=ambient_key,
        )

        self._current_ambient = ambient_key
        logger.debug(f"Ambient playing: {ambient_key}")

        self._events.emit(GameEvent.AMBIENT_CHANGED, ambient_key=ambient_key)

    def stop_ambient(self) -> None:
        """Stop current ambient loop."""
        if self._current_ambient:
            self._sfx_player.stop_loop(self._current_ambient)
            self._current_ambient = None
            logger.debug("Ambient stopped")

    # ==================== VOLUME CONTROL ====================

    def set_master_volume(self, volume: float) -> None:
        """Set master volume (0-1)."""
        self._master_volume = max(0.0, min(1.0, volume))
        logger.info(f"Master volume: {self._master_volume:.0%}")

    def set_music_volume(self, volume: float) -> None:
        """Set music volume (0-1)."""
        self._music_volume = max(0.0, min(1.0, volume))
        logger.info(f"Music volume: {self._music_volume:.0%}")

    def set_sfx_volume(self, volume: float) -> None:
        """Set SFX volume (0-1)."""
        self._sfx_volume = max(0.0, min(1.0, volume))
        logger.info(f"SFX volume: {self._sfx_volume:.0%}")

    def set_ambient_volume(self, volume: float) -> None:
        """Set ambient volume (0-1)."""
        self._ambient_volume = max(0.0, min(1.0, volume))
        logger.info(f"Ambient volume: {self._ambient_volume:.0%}")

    def mute(self) -> None:
        """Mute all audio."""
        self._is_muted = True
        self._music_player.set_volume(0)
        self._sfx_player.set_volume(0)
        logger.info("Audio muted")

    def unmute(self) -> None:
        """Unmute all audio."""
        self._is_muted = False
        new_music_vol = self._music_volume * self._master_volume
        new_sfx_vol = self._sfx_volume * self._master_volume
        self._music_player.set_volume(new_music_vol)
        self._sfx_player.set_volume(new_sfx_vol)
        logger.info("Audio unmuted")

    def toggle_mute(self) -> bool:
        """Toggle mute state. Returns new mute state."""
        if self._is_muted:
            self.unmute()
        else:
            self.mute()
        return self._is_muted

    # ==================== EVENT HANDLERS ====================

    def _on_stage_started(self, **kwargs) -> None:
        """Play stage music when stage starts."""
        stage_id = kwargs.get("stage_id", 1)
        track_key = f"stage{stage_id}"
        self.play_music(track_key)

    def _on_boss_encounter(self, **kwargs) -> None:
        """Switch to boss music."""
        stage_id = kwargs.get("stage_id", 1)
        if stage_id == 5:
            self.play_music("boss_final", fade_in=0.3)
        else:
            self.play_music("boss_battle", fade_in=0.3)

    def _on_boss_defeated(self, **kwargs) -> None:
        """Return to stage music after boss defeat."""
        stage_id = kwargs.get("stage_id", 1)
        self.play_music(f"stage{stage_id}", fade_in=0.5)

    def _on_game_over(self, **kwargs) -> None:
        """Play game over music."""
        self.stop_ambient()
        self.play_music("gameover", fade_in=0.3)

    def _on_game_win(self, **kwargs) -> None:
        """Play credits music on game win."""
        self.stop_ambient()
        self.play_music("credits", fade_in=1.0)

    def _on_music_changed_request(self, **kwargs) -> None:
        """Handle external music change request."""
        track_key = kwargs.get("track_key", "")
        fade_in = kwargs.get("fade_in", 0.5)
        if track_key:
            self.play_music(track_key, fade_in=fade_in)

    def _on_weapon_fired(self, **kwargs) -> None:
        """Play weapon fire SFX."""
        weapon = kwargs.get("weapon", "DEFAULT")
        sfx_map = {
            "MACHINE_GUN": "mg_fire",
            "SPREAD": "spread_fire",
            "LASER": "laser_fire",
            "FLAME": "flame_fire",
            "BOMB_LAUNCHER": "bomb_launch",
            "DEFAULT": "mg_fire",
        }
        sfx_key = sfx_map.get(weapon, "mg_fire")
        self.play_sfx(sfx_key)

    def _on_player_jumped(self, **kwargs) -> None:
        self.play_sfx("player_jump")

    def _on_player_hit(self, **kwargs) -> None:
        barrier = kwargs.get("barrier_absorbed", False)
        if barrier:
            self.play_sfx("barrier_break")
        else:
            self.play_sfx("player_hurt")

    def _on_player_died(self, **kwargs) -> None:
        self.play_sfx("player_death")

    def _on_enemy_killed(self, **kwargs) -> None:
        enemy_type = kwargs.get("enemy_type", "SOLDIER")
        sfx_map = {
            "SOLDIER": "enemy_death_1",
            "SPIDER_BOT": "enemy_death_2",
            "ZOMBIE": "enemy_death_3",
            "PARASITE_BUG": "enemy_death_bug",
            "WHISPERER": "enemy_death_2",
        }
        sfx_key = sfx_map.get(enemy_type, "enemy_death_1")
        self.play_sfx(sfx_key)

    def _on_item_picked_up(self, **kwargs) -> None:
        self.play_sfx("item_pickup")

    def _on_cure_used(self, **kwargs) -> None:
        self.play_sfx("item_cure")

    def _on_bomb_activated(self, **kwargs) -> None:
        self.play_sfx("bomb_explode")

    def _on_boss_damaged(self, **kwargs) -> None:
        self.play_sfx("boss_hit")

    def _on_boss_phase_changed(self, **kwargs) -> None:
        self.play_sfx("boss_phase_change")

    def _on_sfx_request(self, **kwargs) -> None:
        sfx_name = kwargs.get("sfx_name", "")
        volume = kwargs.get("volume", None)
        if sfx_name:
            self.play_sfx(sfx_name, volume_override=volume)

    def _on_jumpscare(self, **kwargs) -> None:
        scare_name = kwargs.get("scare_name", "")
        # Audio is handled by JumpScareManager via REQUEST_HORROR_AUDIO

    def _on_hallucination_started(self, **kwargs) -> None:
        self.play_ambient("ambient_drone")

    def _on_hallucination_ended(self, **kwargs) -> None:
        self.stop_ambient()

    def _on_parasite_bug(self, **kwargs) -> None:
        self.play_horror_sound("scratch_metal")

    def _on_bug_shaken_off(self, **kwargs) -> None:
        self.play_sfx("enemy_death_bug")

    def _on_infection_changed(self, **kwargs) -> None:
        new_stage = kwargs.get("new_stage")
        if new_stage and hasattr(new_stage, 'value') and new_stage.value >= 2:
            import random
            if random.random() < 0.3:
                whisper = random.choice(["whisper_01", "whisper_02"])
                self.play_horror_sound(whisper)

    def _on_horror_audio_request(self, **kwargs) -> None:
        audio_type = kwargs.get("audio_type", "")
        volume = kwargs.get("volume", None)
        if audio_type:
            self.play_horror_sound(audio_type, volume_override=volume)

    def _on_stage_ambient(self, **kwargs) -> None:
        stage_id = kwargs.get("stage_id", 1)
        ambient_map = {
            1: "wind_city",
            2: "water_drip",
            3: "swamp_ambient",
            4: "machine_hum",
            5: "hive_pulse",
        }
        ambient_key = ambient_map.get(stage_id, "")
        if ambient_key:
            self.play_ambient(ambient_key)

    def _on_stage_completed(self, **kwargs) -> None:
        self.stop_ambient()

    # ==================== UTILITY ====================

    def get_status(self) -> dict:
        """Get current audio status."""
        return {
            "master_volume": round(self._master_volume, 2),
            "music_volume": round(self._music_volume, 2),
            "sfx_volume": round(self._sfx_volume, 2),
            "ambient_volume": round(self._ambient_volume, 2),
            "is_muted": self._is_muted,
            "current_music": self._current_music,
            "current_ambient": self._current_ambient,
        }

    def reset(self) -> None:
        """Reset audio system."""
        self.stop_music(fade_out=0.1)
        self.stop_ambient()
        self._sfx_player.stop_all()
        logger.debug("AudioManager reset")