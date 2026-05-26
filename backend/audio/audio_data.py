"""
Audio Data for CONTRA: HỒNG THỦY KÝ SINH.
Centralized audio file paths, metadata, and configuration.
"""

from typing import Dict, List


class AudioDatabase:
    """Central database of all audio files and their metadata."""

    # ==================== MUSIC TRACKS ====================
    MUSIC: Dict[str, dict] = {
        "menu_theme": {
            "path": "audio/music/menu_theme.ogg",
            "loop": True,
            "volume": 0.6,
            "fade_in": 1.0,
            "description": "Main menu theme - dark ambient"
        },
        "stage1": {
            "path": "audio/music/stage1_city.ogg",
            "loop": True,
            "volume": 0.7,
            "fade_in": 0.5,
            "description": "Stage 1: City drums, bass, heroic"
        },
        "stage2": {
            "path": "audio/music/stage2_lab.ogg",
            "loop": True,
            "volume": 0.65,
            "fade_in": 0.5,
            "description": "Stage 2: Industrial, water drips, whispers"
        },
        "stage3": {
            "path": "audio/music/stage3_swamp.ogg",
            "loop": True,
            "volume": 0.6,
            "fade_in": 0.5,
            "description": "Stage 3: Bubbling, flute, insects"
        },
        "stage4": {
            "path": "audio/music/stage4_factory.ogg",
            "loop": True,
            "volume": 0.7,
            "fade_in": 0.5,
            "description": "Stage 4: Machine beats, saws, hammers"
        },
        "stage5": {
            "path": "audio/music/stage5_hive.ogg",
            "loop": True,
            "volume": 0.65,
            "fade_in": 0.5,
            "description": "Stage 5: Female choir, heartbeat, breathing"
        },
        "boss_battle": {
            "path": "audio/music/boss_battle.ogg",
            "loop": True,
            "volume": 0.8,
            "fade_in": 0.3,
            "description": "Boss battle - intense, fast tempo"
        },
        "boss_final": {
            "path": "audio/music/boss_final.ogg",
            "loop": True,
            "volume": 0.85,
            "fade_in": 0.3,
            "description": "Final boss - epic, choir, heartbeat"
        },
        "gameover": {
            "path": "audio/music/gameover.ogg",
            "loop": False,
            "volume": 0.7,
            "fade_in": 0.0,
            "description": "Game over theme"
        },
        "credits": {
            "path": "audio/music/credits.ogg",
            "loop": True,
            "volume": 0.5,
            "fade_in": 1.0,
            "description": "Credits music"
        },
    }

    # ==================== SFX ====================
    SFX: Dict[str, dict] = {
        # Weapons
        "mg_fire": {
            "path": "audio/sfx/mg_fire.wav",
            "volume": 0.7,
            "variations": 3,
            "pitch_range": (0.95, 1.05),
            "description": "Machine gun fire"
        },
        "spread_fire": {
            "path": "audio/sfx/spread_fire.wav",
            "volume": 0.75,
            "variations": 2,
            "pitch_range": (0.95, 1.05),
            "description": "Spread shot fire"
        },
        "laser_fire": {
            "path": "audio/sfx/laser_fire.wav",
            "volume": 0.6,
            "variations": 1,
            "pitch_range": (1.0, 1.0),
            "description": "Laser beam fire"
        },
        "flame_fire": {
            "path": "audio/sfx/flame_fire.wav",
            "volume": 0.7,
            "variations": 2,
            "pitch_range": (0.9, 1.1),
            "description": "Flame thrower"
        },
        "bomb_launch": {
            "path": "audio/sfx/bomb_launch.wav",
            "volume": 0.8,
            "variations": 1,
            "pitch_range": (1.0, 1.0),
            "description": "Bomb launched"
        },
        "bomb_explode": {
            "path": "audio/sfx/bomb_explode.wav",
            "volume": 1.0,
            "variations": 2,
            "pitch_range": (0.9, 1.1),
            "description": "Bomb explosion"
        },

        # Player
        "player_jump": {
            "path": "audio/sfx/player_jump.wav",
            "volume": 0.5,
            "variations": 2,
            "pitch_range": (0.95, 1.05),
            "description": "Player jump"
        },
        "player_hurt": {
            "path": "audio/sfx/player_hurt.wav",
            "volume": 0.8,
            "variations": 2,
            "pitch_range": (0.95, 1.05),
            "description": "Player hurt"
        },
        "player_death": {
            "path": "audio/sfx/player_death.wav",
            "volume": 0.9,
            "variations": 1,
            "pitch_range": (1.0, 1.0),
            "description": "Player death"
        },
        "item_pickup": {
            "path": "audio/sfx/item_pickup.wav",
            "volume": 0.6,
            "variations": 1,
            "pitch_range": (1.0, 1.0),
            "description": "Item collected"
        },
        "item_cure": {
            "path": "audio/sfx/item_cure.wav",
            "volume": 0.7,
            "variations": 1,
            "pitch_range": (1.0, 1.0),
            "description": "Cure item - healing chime"
        },
        "barrier_break": {
            "path": "audio/sfx/barrier_break.wav",
            "volume": 0.7,
            "variations": 1,
            "pitch_range": (1.0, 1.0),
            "description": "Barrier shield breaks"
        },

        # Enemies
        "enemy_death_1": {
            "path": "audio/sfx/enemy_death_1.wav",
            "volume": 0.6,
            "variations": 3,
            "pitch_range": (0.9, 1.1),
            "description": "Soldier death"
        },
        "enemy_death_2": {
            "path": "audio/sfx/enemy_death_2.wav",
            "volume": 0.6,
            "variations": 2,
            "pitch_range": (0.9, 1.1),
            "description": "Spider bot death"
        },
        "enemy_death_3": {
            "path": "audio/sfx/enemy_death_3.wav",
            "volume": 0.65,
            "variations": 2,
            "pitch_range": (0.9, 1.1),
            "description": "Zombie death"
        },
        "enemy_death_bug": {
            "path": "audio/sfx/enemy_death_bug.wav",
            "volume": 0.4,
            "variations": 2,
            "pitch_range": (1.0, 1.2),
            "description": "Parasite bug squish"
        },

        # Boss
        "boss_roar": {
            "path": "audio/sfx/boss_roar.wav",
            "volume": 0.9,
            "variations": 2,
            "pitch_range": (0.9, 1.1),
            "description": "Boss roar / entrance"
        },
        "boss_hit": {
            "path": "audio/sfx/boss_hit.wav",
            "volume": 0.8,
            "variations": 2,
            "pitch_range": (0.95, 1.05),
            "description": "Boss hit reaction"
        },
        "boss_death": {
            "path": "audio/sfx/boss_death.wav",
            "volume": 1.0,
            "variations": 1,
            "pitch_range": (1.0, 1.0),
            "description": "Boss death explosion"
        },
        "boss_phase_change": {
            "path": "audio/sfx/boss_phase_change.wav",
            "volume": 0.8,
            "variations": 1,
            "pitch_range": (1.0, 1.0),
            "description": "Boss phase transition"
        },

        # UI
        "menu_select": {
            "path": "audio/sfx/menu_select.wav",
            "volume": 0.5,
            "variations": 1,
            "pitch_range": (1.0, 1.0),
            "description": "Menu option selected"
        },
        "menu_confirm": {
            "path": "audio/sfx/menu_confirm.wav",
            "volume": 0.6,
            "variations": 1,
            "pitch_range": (1.0, 1.0),
            "description": "Menu confirm action"
        },
        "menu_back": {
            "path": "audio/sfx/menu_back.wav",
            "volume": 0.4,
            "variations": 1,
            "pitch_range": (1.0, 1.0),
            "description": "Menu go back"
        },
    }

    # ==================== HORROR SOUNDS ====================
    HORROR: Dict[str, dict] = {
        "whisper_01": {
            "path": "audio/horror/whisper_01.wav",
            "volume": 0.5,
            "loop": False,
            "description": "Male whisper: 'You're already dead'"
        },
        "whisper_02": {
            "path": "audio/horror/whisper_02.wav",
            "volume": 0.5,
            "loop": False,
            "description": "Female whisper: 'Join us'"
        },
        "footsteps": {
            "path": "audio/horror/footsteps.wav",
            "volume": 0.4,
            "loop": True,
            "description": "Footsteps behind you"
        },
        "scratch_metal": {
            "path": "audio/horror/scratch_metal.wav",
            "volume": 0.6,
            "loop": False,
            "description": "Fingernails scratching metal"
        },
        "jumpscare_scream": {
            "path": "audio/horror/jumpscare_scream.wav",
            "volume": 1.0,
            "loop": False,
            "description": "Loud scream for jump-scares"
        },
        "jumpscare_whisper": {
            "path": "audio/horror/jumpscare_whisper.wav",
            "volume": 0.9,
            "loop": False,
            "description": "Close whisper 'I'm sorry...'"
        },
        "jumpscare_female_whisper": {
            "path": "audio/horror/jumpscare_female_whisper.wav",
            "volume": 0.85,
            "loop": False,
            "description": "Female whisper: 'You're inside me now'"
        },
        "jumpscare_crush": {
            "path": "audio/horror/jumpscare_crush.wav",
            "volume": 0.95,
            "loop": False,
            "description": "Crushing machine + scream"
        },
        "jumpscare_silent_scream": {
            "path": "audio/horror/jumpscare_silent_scream.wav",
            "volume": 0.7,
            "loop": False,
            "description": "Silent scream - distorted player voice"
        },
        "heartbeat_slow": {
            "path": "audio/horror/heartbeat_slow.wav",
            "volume": 0.4,
            "loop": True,
            "description": "Slow heartbeat (stage 5 ambient)"
        },
        "heartbeat_fast": {
            "path": "audio/horror/heartbeat_fast.wav",
            "volume": 0.5,
            "loop": True,
            "description": "Fast heartbeat (boss fight)"
        },
        "glitch_buzz": {
            "path": "audio/horror/glitch_buzz.wav",
            "volume": 0.3,
            "loop": False,
            "description": "Electronic glitch/buzz"
        },
        "ambient_drone": {
            "path": "audio/horror/ambient_drone.wav",
            "volume": 0.3,
            "loop": True,
            "description": "Low ambient drone for tension"
        },
        "scream_chorus": {
            "path": "audio/horror/scream_chorus.wav",
            "volume": 0.7,
            "loop": False,
            "description": "Multiple voices screaming in pain"
        },
        "flesh_scream": {
            "path": "audio/horror/flesh_scream.wav",
            "volume": 0.65,
            "loop": False,
            "description": "Wet flesh sounds with screaming"
        },
    }

    # ==================== AMBIENT LOOPS ====================
    AMBIENT: Dict[str, dict] = {
        "wind_city": {
            "path": "audio/ambient/wind_city.wav",
            "volume": 0.3,
            "loop": True,
            "description": "City wind and distant explosions"
        },
        "water_drip": {
            "path": "audio/ambient/water_drip.wav",
            "volume": 0.25,
            "loop": True,
            "description": "Water dripping in lab"
        },
        "swamp_ambient": {
            "path": "audio/ambient/swamp_ambient.wav",
            "volume": 0.3,
            "loop": True,
            "description": "Swamp insects and bubbling"
        },
        "machine_hum": {
            "path": "audio/ambient/machine_hum.wav",
            "volume": 0.35,
            "loop": True,
            "description": "Factory machine background hum"
        },
        "hive_pulse": {
            "path": "audio/ambient/hive_pulse.wav",
            "volume": 0.4,
            "loop": True,
            "description": "Organic hive pulsing"
        },
    }

    @classmethod
    def get_music_track(cls, track_key: str) -> dict:
        """Get music track metadata."""
        return cls.MUSIC.get(track_key, cls.MUSIC.get("menu_theme", {}))

    @classmethod
    def get_sfx(cls, sfx_key: str) -> dict:
        """Get SFX metadata."""
        return cls.SFX.get(sfx_key, {})

    @classmethod
    def get_horror_sound(cls, sound_key: str) -> dict:
        """Get horror sound metadata."""
        return cls.HORROR.get(sound_key, {})

    @classmethod
    def get_ambient(cls, ambient_key: str) -> dict:
        """Get ambient loop metadata."""
        return cls.AMBIENT.get(ambient_key, {})

    @classmethod
    def get_all_music_keys(cls) -> list:
        """Get all music track keys."""
        return list(cls.MUSIC.keys())

    @classmethod
    def get_all_sfx_keys(cls) -> list:
        """Get all SFX keys."""
        return list(cls.SFX.keys())

    @classmethod
    def get_all_horror_keys(cls) -> list:
        """Get all horror sound keys."""
        return list(cls.HORROR.keys())

    @classmethod
    def get_all_ambient_keys(cls) -> list:
        """Get all ambient loop keys."""
        return list(cls.AMBIENT.keys())