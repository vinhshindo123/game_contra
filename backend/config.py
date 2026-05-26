"""
Game configuration constants for CONTRA: HỒNG THỦY KÝ SINH.
All game balance values, enums, and paths are defined here.
"""

from enum import Enum, auto
from typing import Final, Dict, List, Tuple
import os


# ============================================================
# GAME METADATA
# ============================================================
GAME_TITLE: Final[str] = "CONTRA: HỒNG THỦY KÝ SINH"
GAME_TITLE_EN: Final[str] = "Contra: Parasite Deluge - The Last War"
GAME_VERSION: Final[str] = "2.0.0"
TARGET_FPS: Final[int] = 60
TARGET_FPS_WEBCAM: Final[int] = 30


# ============================================================
# SCREEN SETTINGS
# ============================================================
SCREEN_WIDTH: Final[int] = 1280
SCREEN_HEIGHT: Final[int] = 720
VIRTUAL_WIDTH: Final[int] = 426    # Base resolution for pixel art scaling
VIRTUAL_HEIGHT: Final[int] = 240
SCREEN_SCALE: Final[int] = 3       # 426*3 ≈ 1280, 240*3 = 720


# ============================================================
# ASSET PATHS
# ============================================================
ASSETS_BASE: Final[str] = "frontend/static/assets"

SPRITE_PATHS: Final[Dict[str, str]] = {
    # Player
    "player_idle": os.path.join(ASSETS_BASE, "sprites/player/player_idle.png"),
    "player_run": os.path.join(ASSETS_BASE, "sprites/player/player_run.png"),
    "player_jump": os.path.join(ASSETS_BASE, "sprites/player/player_jump.png"),
    "player_shoot": os.path.join(ASSETS_BASE, "sprites/player/player_shoot.png"),
    "player_hurt": os.path.join(ASSETS_BASE, "sprites/player/player_hurt.png"),
    "player_death": os.path.join(ASSETS_BASE, "sprites/player/player_death.png"),
    "player_infected": os.path.join(ASSETS_BASE, "sprites/player/player_infected.png"),
    # Enemies
    "enemy_soldier": os.path.join(ASSETS_BASE, "sprites/enemies/soldier.png"),
    "enemy_spider_bot": os.path.join(ASSETS_BASE, "sprites/enemies/spider_bot.png"),
    "enemy_whisperer": os.path.join(ASSETS_BASE, "sprites/enemies/whisperer.png"),
    "enemy_zombie": os.path.join(ASSETS_BASE, "sprites/enemies/zombie.png"),
    "enemy_parasite_bug": os.path.join(ASSETS_BASE, "sprites/enemies/parasite_bug.png"),
    # Bosses
    "boss1_heli": os.path.join(ASSETS_BASE, "sprites/bosses/boss1_heli.png"),
    "boss2_spider_tank": os.path.join(ASSETS_BASE, "sprites/bosses/boss2_spider_tank.png"),
    "boss3_flesh_mass": os.path.join(ASSETS_BASE, "sprites/bosses/boss3_flesh_mass.png"),
    "boss4_twin_crushers": os.path.join(ASSETS_BASE, "sprites/bosses/boss4_twin_crushers.png"),
    "boss5_hive_heart": os.path.join(ASSETS_BASE, "sprites/bosses/boss5_hive_heart.png"),
    # Items
    "item_m": os.path.join(ASSETS_BASE, "sprites/items/item_m.png"),
    "item_s": os.path.join(ASSETS_BASE, "sprites/items/item_s.png"),
    "item_l": os.path.join(ASSETS_BASE, "sprites/items/item_l.png"),
    "item_f": os.path.join(ASSETS_BASE, "sprites/items/item_f.png"),
    "item_r": os.path.join(ASSETS_BASE, "sprites/items/item_r.png"),
    "item_b": os.path.join(ASSETS_BASE, "sprites/items/item_b.png"),
    "item_x": os.path.join(ASSETS_BASE, "sprites/items/item_x.png"),
    "item_c": os.path.join(ASSETS_BASE, "sprites/items/item_c.png"),
    # Effects
    "bullet_mg": os.path.join(ASSETS_BASE, "sprites/effects/bullet_mg.png"),
    "bullet_spread": os.path.join(ASSETS_BASE, "sprites/effects/bullet_spread.png"),
    "bullet_laser": os.path.join(ASSETS_BASE, "sprites/effects/bullet_laser.png"),
    "bullet_flame": os.path.join(ASSETS_BASE, "sprites/effects/bullet_flame.png"),
    "bullet_bomb": os.path.join(ASSETS_BASE, "sprites/effects/bullet_bomb.png"),
    "explosion": os.path.join(ASSETS_BASE, "sprites/effects/explosion.png"),
    "blood_particle": os.path.join(ASSETS_BASE, "sprites/effects/blood_particle.png"),
    "parasite_bug_overlay": os.path.join(ASSETS_BASE, "sprites/effects/parasite_bug_overlay.png"),
    "glitch_scanline": os.path.join(ASSETS_BASE, "sprites/effects/glitch_scanline.png"),
}

BACKGROUND_PATHS: Final[Dict[str, str]] = {
    "menu_bg": os.path.join(ASSETS_BASE, "backgrounds/menu_bg.png"),
    "menu_parallax_far": os.path.join(ASSETS_BASE, "backgrounds/menu_parallax_far.png"),
    "menu_parallax_mid": os.path.join(ASSETS_BASE, "backgrounds/menu_parallax_mid.png"),
    "menu_parallax_near": os.path.join(ASSETS_BASE, "backgrounds/menu_parallax_near.png"),
    "stage1": os.path.join(ASSETS_BASE, "backgrounds/stage1_city.png"),
    "stage2": os.path.join(ASSETS_BASE, "backgrounds/stage2_lab.png"),
    "stage3": os.path.join(ASSETS_BASE, "backgrounds/stage3_swamp.png"),
    "stage4": os.path.join(ASSETS_BASE, "backgrounds/stage4_factory.png"),
    "stage5": os.path.join(ASSETS_BASE, "backgrounds/stage5_hive.png"),
}

UI_PATHS: Final[Dict[str, str]] = {
    "logo": os.path.join(ASSETS_BASE, "ui/logo.png"),
    "health_bar": os.path.join(ASSETS_BASE, "ui/health_bar.png"),
    "health_bar_bg": os.path.join(ASSETS_BASE, "ui/health_bar_bg.png"),
    "infection_bar": os.path.join(ASSETS_BASE, "ui/infection_bar.png"),
    "infection_bar_bg": os.path.join(ASSETS_BASE, "ui/infection_bar_bg.png"),
    "weapon_frame": os.path.join(ASSETS_BASE, "ui/weapon_frame.png"),
    "bomb_icon": os.path.join(ASSETS_BASE, "ui/bomb_icon.png"),
    "boss_health_bar": os.path.join(ASSETS_BASE, "ui/boss_health_bar.png"),
    "boss_health_bar_bg": os.path.join(ASSETS_BASE, "ui/boss_health_bar_bg.png"),
    "menu_pointer": os.path.join(ASSETS_BASE, "ui/menu_pointer.png"),
    "button_normal": os.path.join(ASSETS_BASE, "ui/button_normal.png"),
    "button_hover": os.path.join(ASSETS_BASE, "ui/button_hover.png"),
    "overlay_vignette": os.path.join(ASSETS_BASE, "ui/overlay_vignette.png"),
    "screen_crack": os.path.join(ASSETS_BASE, "ui/screen_crack.png"),
    "loading_screen": os.path.join(ASSETS_BASE, "ui/loading_screen.png"),
    "frame_corners": os.path.join(ASSETS_BASE, "ui/frame_corners.png"),
    "hand_guide_overlay": os.path.join(ASSETS_BASE, "ui/hand_guide_overlay.png"),
}

AUDIO_PATHS: Final[Dict[str, str]] = {
    "menu_theme": os.path.join(ASSETS_BASE, "audio/music/menu_theme.ogg"),
    "stage1": os.path.join(ASSETS_BASE, "audio/music/stage1_city.ogg"),
    "stage2": os.path.join(ASSETS_BASE, "audio/music/stage2_lab.ogg"),
    "stage3": os.path.join(ASSETS_BASE, "audio/music/stage3_swamp.ogg"),
    "stage4": os.path.join(ASSETS_BASE, "audio/music/stage4_factory.ogg"),
    "stage5": os.path.join(ASSETS_BASE, "audio/music/stage5_hive.ogg"),
    "boss_battle": os.path.join(ASSETS_BASE, "audio/music/boss_battle.ogg"),
    "gameover": os.path.join(ASSETS_BASE, "audio/music/gameover.ogg"),
}


# ============================================================
# PLAYER SETTINGS
# ============================================================
PLAYER_MAX_HEALTH: Final[int] = 1           # Classic Contra: 1 hit death
PLAYER_START_LIVES: Final[int] = 3
PLAYER_MOVE_SPEED: Final[float] = 4.0        # Pixels per frame at 60fps
PLAYER_JUMP_FORCE: Final[float] = -10.0      # Negative = upward
PLAYER_GRAVITY: Final[float] = 0.6
PLAYER_MAX_WEAPONS: Final[int] = 2
PLAYER_INVINCIBLE_TIME: Final[float] = 1.5    # Seconds after hit/respawn
PLAYER_SPRITE_WIDTH: Final[int] = 64
PLAYER_SPRITE_HEIGHT: Final[int] = 64
PLAYER_HITBOX_WIDTH: Final[int] = 32
PLAYER_HITBOX_HEIGHT: Final[int] = 56


# ============================================================
# GESTURE SETTINGS
# ============================================================
GESTURE_DEADZONE_CENTER: Final[float] = 0.15  # ±15% from center = no movement
GESTURE_DEADZONE_FULL: Final[float] = 0.45    # >45% from center = full speed
GESTURE_SMOOTHING_FACTOR: Final[float] = 0.7   # EMA smoothing (0-1, higher = smoother)
GESTURE_CALM_HOLD_TIME: Final[float] = 1.5     # Seconds to hold calm pose
GESTURE_X_POSE_COOLDOWN: Final[float] = 2.0    # Seconds between bomb detections
GESTURE_SHAKE_VELOCITY_THRESHOLD: Final[float] = 0.3  # Hand velocity for shake detection
GESTURE_SHAKE_OFF_TIME: Final[float] = 2.0     # Seconds to shake off parasites

# MediaPipe settings
MEDIAPIPE_MAX_HANDS: Final[int] = 2
MEDIAPIPE_DETECTION_CONFIDENCE: Final[float] = 0.6
MEDIAPIPE_TRACKING_CONFIDENCE: Final[float] = 0.5
MEDIAPIPE_MODEL_COMPLEXITY: Final[int] = 1  # 0=Lite, 1=Full, 2=Heavy


# ============================================================
# PARASITE / INFECTION SETTINGS (CỐT LÕI)
# ============================================================
INFECTION_MAX: Final[float] = 100.0
INFECTION_STAGE_1_THRESHOLD: Final[float] = 30.0   # Mild distortion, whispers
INFECTION_STAGE_2_THRESHOLD: Final[float] = 60.0   # Hallucinations, wall bleeding
INFECTION_STAGE_3_THRESHOLD: Final[float] = 90.0   # Loss of control, random fire
INFECTION_CURE_AMOUNT: Final[float] = 40.0         # Item C reduction
INFECTION_PER_SECOND_IN_FOG: Final[float] = 2.0    # Standing in Miasma fog
INFECTION_PER_LASER_SHOT: Final[float] = 0.5
INFECTION_PER_BOMB_SHOT: Final[float] = 1.0
INFECTION_PER_ENEMY_TOUCH: Final[float] = 15.0
INFECTION_CALM_REDUCTION: Final[float] = 5.0       # Per calm gesture performed
INFECTION_BUG_FAIL_PENALTY: Final[float] = 15.0    # Failed to shake off bugs


# ============================================================
# ENUMS
# ============================================================

class GameState(Enum):
    """Main game states."""
    BOOT = auto()
    MAIN_MENU = auto()
    STAGE_SELECT = auto()
    SETTINGS = auto()
    PLAYING = auto()
    PAUSED = auto()
    CUTSCENE = auto()
    BOSS_INTRO = auto()
    GAME_OVER = auto()
    CREDITS = auto()


class PlayerState(Enum):
    """Player character states."""
    IDLE = auto()
    RUNNING = auto()
    JUMPING = auto()
    FALLING = auto()
    SHOOTING = auto()
    HURT = auto()
    DEAD = auto()
    TRANSFORMED = auto()  # Turned into Red Talon monster
    INVINCIBLE = auto()


class PlayerFacing(Enum):
    """Direction player is facing."""
    LEFT = auto()
    RIGHT = auto()


class WeaponType(Enum):
    """All weapon types."""
    DEFAULT = auto()        # Basic single shot
    MACHINE_GUN = auto()    # M
    SPREAD = auto()         # S
    LASER = auto()          # L (increases infection)
    FLAME = auto()          # F
    BOMB_LAUNCHER = auto()  # X (increases infection rapidly)
    RAPID_FIRE = auto()     # R (speed modifier)


class EnemyType(Enum):
    """All enemy types."""
    SOLDIER = auto()
    SPIDER_BOT = auto()
    WHISPERER = auto()
    ZOMBIE = auto()
    PARASITE_BUG = auto()
    TURRET = auto()
    STITCHED_WORKER = auto()


class InfectionStage(Enum):
    """Parasite infection stages."""
    CLEAN = 0        # 0-30%
    STAGE_1 = 1      # 30-60%: Distortion
    STAGE_2 = 2      # 60-90%: Hallucinations
    STAGE_3 = 3      # 90-99%: Loss of control
    TRANSFORMED = 4  # 100%: Became monster


class GestureType(Enum):
    """Recognized hand gestures."""
    OPEN_HAND = auto()       # Xòe bàn tay → Movement
    FIST = auto()            # Nắm đấm → Stop
    FIST_UP = auto()         # Nắm đấm giơ lên → Jump
    GUN_POSE = auto()        # Ngón trỏ chỉ → Shooting aim
    TRIGGER_PULL = auto()    # Ngón trỏ co lại → Fire
    PINCH = auto()           # Chụm 5 ngón → Switch weapon
    X_POSE = auto()          # Two hands crossed → Bomb
    SHAKE = auto()           # Vẩy tay → Shake off bugs
    CALM_POSE = auto()       # Two hands open, steady → Calm
    TEAR = auto()            # Fist + pull down → Tear illusion
    UNKNOWN = auto()         # Unrecognized gesture


class BossPhase(Enum):
    """Boss fight phases."""
    INTRO = auto()
    PHASE_1 = auto()
    PHASE_2 = auto()
    PHASE_3 = auto()
    PHASE_FINAL = auto()
    DEATH = auto()


class ItemType(Enum):
    """Item/power-up types."""
    WEAPON_M = auto()    # Machine Gun
    WEAPON_S = auto()    # Spread
    WEAPON_L = auto()    # Laser
    WEAPON_F = auto()    # Flame
    WEAPON_X = auto()    # Bomb Launcher
    RAPID_FIRE = auto()  # R
    BARRIER = auto()     # B
    CURE = auto()        # C


# ============================================================
# WEAPON BALANCE
# ============================================================

WEAPON_DAMAGE: Final[Dict[WeaponType, int]] = {
    WeaponType.DEFAULT: 1,
    WeaponType.MACHINE_GUN: 1,
    WeaponType.SPREAD: 1,
    WeaponType.LASER: 3,
    WeaponType.FLAME: 2,
    WeaponType.BOMB_LAUNCHER: 5,
}

WEAPON_FIRE_RATE: Final[Dict[WeaponType, float]] = {
    WeaponType.DEFAULT: 4.0,
    WeaponType.MACHINE_GUN: 8.0,
    WeaponType.SPREAD: 3.0,
    WeaponType.LASER: 5.0,
    WeaponType.FLAME: 6.0,
    WeaponType.BOMB_LAUNCHER: 1.0,
}

WEAPON_BULLET_SPEED: Final[Dict[WeaponType, float]] = {
    WeaponType.DEFAULT: 8.0,
    WeaponType.MACHINE_GUN: 10.0,
    WeaponType.SPREAD: 7.0,
    WeaponType.LASER: 20.0,
    WeaponType.FLAME: 5.0,
    WeaponType.BOMB_LAUNCHER: 4.0,
}

WEAPON_INFECTION_COST: Final[Dict[WeaponType, float]] = {
    WeaponType.DEFAULT: 0.0,
    WeaponType.MACHINE_GUN: 0.0,
    WeaponType.SPREAD: 0.0,
    WeaponType.LASER: 0.5,
    WeaponType.FLAME: 0.0,
    WeaponType.BOMB_LAUNCHER: 1.0,
}

WEAPON_SYMBOLS: Final[Dict[WeaponType, str]] = {
    WeaponType.DEFAULT: "",
    WeaponType.MACHINE_GUN: "M",
    WeaponType.SPREAD: "S",
    WeaponType.LASER: "L",
    WeaponType.FLAME: "F",
    WeaponType.BOMB_LAUNCHER: "X",
    WeaponType.RAPID_FIRE: "R",
}

WEAPON_AMMO: Final[Dict[WeaponType, int]] = {
    WeaponType.DEFAULT: -1,    # Infinite
    WeaponType.MACHINE_GUN: -1,
    WeaponType.SPREAD: -1,
    WeaponType.LASER: -1,
    WeaponType.FLAME: -1,
    WeaponType.BOMB_LAUNCHER: 10,
}


# ============================================================
# ENEMY BALANCE
# ============================================================

@staticmethod
def get_enemy_stats() -> Dict[EnemyType, Dict]:
    """Get base stats for all enemy types."""
    return {
        EnemyType.SOLDIER: {"hp": 2, "speed": 2.0, "damage": 1, "score": 100},
        EnemyType.SPIDER_BOT: {"hp": 3, "speed": 3.0, "damage": 1, "score": 200},
        EnemyType.WHISPERER: {"hp": 5, "speed": 1.0, "damage": 0, "score": 300},
        EnemyType.ZOMBIE: {"hp": 1, "speed": 1.5, "damage": 1, "score": 50},
        EnemyType.PARASITE_BUG: {"hp": 1, "speed": 5.0, "damage": 0, "score": 25},
        EnemyType.TURRET: {"hp": 4, "speed": 0.0, "damage": 2, "score": 150},
        EnemyType.STITCHED_WORKER: {"hp": 3, "speed": 2.5, "damage": 2, "score": 200},
    }


# ============================================================
# BOSS BALANCE
# ============================================================

@staticmethod
def get_boss_stats() -> Dict[int, Dict]:
    """Get base stats for all bosses. Key = stage number."""
    return {
        1: {"name": "Trực Thăng Nhiễm Nấm", "hp": 50, "phases": 2, "score": 1000},
        2: {"name": "Xe Tăng Nhện", "hp": 80, "phases": 3, "score": 2000},
        3: {"name": "Khối Thịt Ký Sinh", "hp": 100, "phases": 2, "score": 3000},
        4: {"name": "Tay Đập Đôi", "hp": 120, "phases": 2, "score": 4000},
        5: {"name": "Tim Tổ Ong", "hp": 200, "phases": 3, "score": 10000},
    }


# ============================================================
# ITEM DROP RATES
# ============================================================

ITEM_DROP_RATES: Final[Dict[str, float]] = {
    "M": 0.15,    # Machine Gun: 15% from soldiers
    "S": 0.05,    # Spread: 5% from soldiers
    "L": 0.05,    # Laser: 5% from spider bots
    "F": 0.05,    # Flame: 5% from spider bots
    "R": 0.08,    # Rapid Fire: 8% from special enemies
    "B": 0.03,    # Barrier: 3% from any enemy
    "X": 0.02,    # Bomb Launcher: 2% from bosses only
    "C": 0.005,   # Cure: 0.5% from any enemy (EXTREMELY RARE)
}

BOSS_DROP_TABLE: Final[Dict[int, List[str]]] = {
    1: ["M", "S", "B"],     # Boss 1 drops
    2: ["F", "L", "B"],     # Boss 2 drops
    3: ["R", "C"],           # Boss 3 drops (higher Cure chance)
    4: ["M", "S", "R", "X"], # Boss 4 drops
    5: ["X", "C", "C"],      # Boss 5 drops (guaranteed Cure)
}


# ============================================================
# STAGE SETTINGS
# ============================================================

class StageID(Enum):
    """Stage identifiers."""
    CITY = 1        # Thành Phố Chạng Vạng
    LAB = 2         # Căn Cứ Ngầm
    SWAMP = 3       # Thác Độc Tố
    FACTORY = 4     # Xưởng Máy
    HIVE = 5        # Tâm Địa Ngục

STAGE_NAMES: Final[Dict[StageID, str]] = {
    StageID.CITY: "Thành Phố Chạng Vạng - Đêm Của Xác Sống",
    StageID.LAB: "Căn Cứ Ngầm - Phòng Thí Nghiệm Bỏ Hoang",
    StageID.SWAMP: "Thác Độc Tố - Đầm Lầy Nấm Mốc",
    StageID.FACTORY: "Xưởng Máy - Lò Sát Sinh Cơ Khí",
    StageID.HIVE: "Tâm Địa Ngục Red Talon - Cung Điện Thịt Sống",
}


# ============================================================
# HORROR / JUMPSCARE SETTINGS
# ============================================================
JUMPSCARE_DURATION: Final[float] = 0.5        # Seconds for image display
JUMPSCARE_COOLDOWN: Final[float] = 30.0       # Minimum seconds between scares
JUMPSCARE_AUDIO_DURATION: Final[float] = 1.5  # Seconds for scream audio

HALLUCINATION_SPAWN_INTERVAL: Final[float] = 15.0  # Seconds between fake spawns
HALLUCINATION_LIFETIME: Final[float] = 3.0         # Seconds fake enemy exists
HALLUCINATION_SPAWN_CHANCE: Final[float] = 0.3     # 30% chance per interval

GLITCH_INTERVAL_MIN: Final[float] = 5.0      # Min seconds between glitches
GLITCH_INTERVAL_MAX: Final[float] = 15.0     # Max seconds between glitches
GLITCH_DURATION: Final[float] = 0.5          # Seconds per glitch

PARASITE_BUG_INTERVAL_MIN: Final[float] = 10.0
PARASITE_BUG_INTERVAL_MAX: Final[float] = 25.0


# ============================================================
# AUDIO SETTINGS
# ============================================================
MASTER_VOLUME: Final[float] = 0.8
MUSIC_VOLUME: Final[float] = 0.6
SFX_VOLUME: Final[float] = 0.8
AMBIENT_VOLUME: Final[float] = 0.5
VOICE_VOLUME: Final[float] = 0.7


# ============================================================
# DIFFICULTY SETTINGS
# ============================================================
class Difficulty(Enum):
    """Game difficulty levels."""
    EASY = auto()
    NORMAL = auto()
    HARD = auto()
    NIGHTMARE = auto()  # Kinh dị tối đa

DIFFICULTY_MULTIPLIERS: Final[Dict[Difficulty, Dict[str, float]]] = {
    Difficulty.EASY: {"enemy_hp": 0.7, "enemy_speed": 0.8, "infection_rate": 0.5, "lives": 5},
    Difficulty.NORMAL: {"enemy_hp": 1.0, "enemy_speed": 1.0, "infection_rate": 1.0, "lives": 3},
    Difficulty.HARD: {"enemy_hp": 1.5, "enemy_speed": 1.3, "infection_rate": 1.5, "lives": 2},
    Difficulty.NIGHTMARE: {"enemy_hp": 2.0, "enemy_speed": 1.5, "infection_rate": 2.0, "lives": 1},
}


# ============================================================
# SPRITE FRAME DATA
# ============================================================

SPRITE_FRAME_DATA: Final[Dict[str, Dict]] = {
    "player_idle": {"frames": 4, "width": 64, "height": 64, "fps": 5},
    "player_run": {"frames": 6, "width": 64, "height": 64, "fps": 10},
    "player_jump": {"frames": 2, "width": 64, "height": 64, "fps": 8},
    "player_shoot": {"frames": 3, "width": 64, "height": 64, "fps": 12},
    "player_hurt": {"frames": 2, "width": 64, "height": 64, "fps": 8},
    "player_death": {"frames": 6, "width": 64, "height": 64, "fps": 10},
    "player_infected": {"frames": 4, "width": 64, "height": 64, "fps": 6},
    "enemy_soldier": {"frames": 3, "width": 48, "height": 48, "fps": 6},
    "enemy_spider_bot": {"frames": 4, "width": 48, "height": 48, "fps": 8},
    "enemy_whisperer": {"frames": 3, "width": 64, "height": 64, "fps": 4},
    "enemy_zombie": {"frames": 3, "width": 48, "height": 48, "fps": 4},
    "enemy_parasite_bug": {"frames": 2, "width": 32, "height": 32, "fps": 12},
    "boss1_heli": {"frames": 3, "width": 256, "height": 128, "fps": 4},
    "boss2_spider_tank": {"frames": 3, "width": 256, "height": 128, "fps": 4},
    "boss3_flesh_mass": {"frames": 3, "width": 256, "height": 128, "fps": 3},
    "boss4_twin_crushers": {"frames": 3, "width": 256, "height": 128, "fps": 6},
    "boss5_hive_heart": {"frames": 3, "width": 256, "height": 128, "fps": 2},
    "explosion": {"frames": 6, "width": 64, "height": 64, "fps": 15},
}


# ============================================================
# API SETTINGS
# ============================================================
API_RATE_LIMIT: Final[str] = "60 per minute"
API_CORS_ORIGINS: Final[List[str]] = ["http://localhost:5000", "http://127.0.0.1:5000"]