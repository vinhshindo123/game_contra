# CONTRA: HỒNG THỦY KÝ SINH - API Reference

## Game Architecture

This document describes the real-time communication protocol between frontend and backend using Socket.IO.

## WebSocket Events

### Client → Server

#### `start_game`
Emitted to start a new game session.

```json
{
  "difficulty": "NORMAL",
  "stage_id": 1
}
```

**Parameters:**
- `difficulty` (string): Game difficulty - "EASY", "NORMAL", "HARD"
- `stage_id` (int): Starting stage (1-5)

---

#### `player_action`
Sent continuously with player input and state.

```json
{
  "action": "input",
  "params": {
    "keys": ["arrowup", "arrowleft"],
    "mouseX": 213,
    "mouseY": 120,
    "mouseDown": false
  }
}
```

**Parameters:**
- `action` (string): "input" for gesture/input control
- `params.keys` (array): Currently pressed keys
- `params.mouseX`, `mouseY` (int): Mouse position in canvas space (0-426, 0-240)
- `params.mouseDown` (bool): Mouse button pressed

---

#### `pause_game`
Pause the current game.

---

#### `resume_game`
Resume a paused game.

---

#### `restart_game`
Restart the current level.

---

### Server → Client

#### `game_state`
Emitted continuously (~60 FPS) with complete game state update.

```json
{
  "player": {
    "x": 100.5,
    "y": 168.0,
    "vx": 5.0,
    "vy": -3.0,
    "health": 100,
    "lives": 3,
    "infection": 25.5,
    "infection_stage": "CLEAN",
    "state": "RUN",
    "facing": "RIGHT",
    "is_grounded": true,
    "is_invincible": false,
    "has_barrier": false,
    "bombs": 2,
    "current_weapon": "MACHINE_GUN",
    "weapons": ["MACHINE_GUN", "LASER"],
    "animation": "run",
    "animation_frame": 2
  },
  "enemies": [
    {
      "x": 350.0,
      "y": 168.0,
      "width": 32,
      "height": 32,
      "type": "soldier",
      "sprite_key": "enemy_soldier",
      "state": "patrol",
      "animation_frame": 1,
      "alive": true,
      "hp": 50,
      "max_hp": 100,
      "facing_right": false
    }
  ],
  "bullets": [
    {
      "x": 150.0,
      "y": 160.0,
      "width": 8,
      "height": 4,
      "vx": 10.0,
      "vy": 0.0,
      "owner": "player"
    }
  ],
  "items": [
    {
      "x": 300.0,
      "y": 150.0,
      "width": 16,
      "height": 16,
      "symbol": "M",
      "name": "Machine Gun Ammo",
      "sprite_key": "item_m",
      "is_rare": false,
      "can_collect": true
    }
  ],
  "boss": null,
  "camera": {
    "x": 0.0,
    "y": 0.0,
    "zoom": 1.0,
    "shake_x": 0,
    "shake_y": 0
  },
  "stage": {
    "id": 1,
    "name": "City at Dusk",
    "background_key": "stage1",
    "ground_y": 168,
    "stage_length": 5000,
    "background_layers": [],
    "hazards": [],
    "has_darkness": false,
    "has_fog": false,
    "boss_spawned": false,
    "progress": 0.0
  },
  "effects": {},
  "hud": {
    "health_percentage": 100,
    "infection_percentage": 25,
    "current_weapon": "MACHINE_GUN",
    "bombs": 2,
    "lives": 3,
    "score": 15000,
    "boss_active": false
  }
}
```

---

#### `game_started`
Emitted when game successfully starts.

```json
{
  "stage": 1,
  "game_state": { /* full game_state */ }
}
```

---

#### `game_paused`
Emitted when game is paused by server.

---

#### `game_resumed`
Emitted when game is resumed by server.

---

#### `game_over`
Emitted when player dies or stage completes.

```json
{
  "type": "death|victory",
  "score": 50000,
  "stage": 1,
  "lives_remaining": 2,
  "reason": "defeated_by_boss"
}
```

---

## Frontend Game State Format

The frontend GameState object maintains the current game state:

```javascript
{
  player: {
    x: number,          // Position X
    y: number,          // Position Y
    vx: number,         // Velocity X
    vy: number,         // Velocity Y
    w: number,          // Width (32)
    h: number,          // Height (48)
    hp: number,         // Health points
    maxHp: number,      // Max health
    facing: 1|-1,       // 1=RIGHT, -1=LEFT
    anim: string,       // Current animation name
    animState: AnimationState,  // Animation object
    onGround: boolean,
    isShooting: boolean,
    isInfected: boolean,
    currentWeapon: string,
    weapons: string[],
    bombCount: number,
    invincibleTimer: number
  },
  enemies: Enemy[],
  bullets: Bullet[],
  items: Item[],
  boss: Boss | null,
  camera: {
    x: number,
    y: number,
    zoom: number,
    shakeX: number,
    shakeY: number
  },
  stage: {
    backgroundKey: string,
    groundY: number,
    platforms: Platform[],
    width: number,
    height: number
  },
  hud: {
    healthPercentage: number,
    infectionPercentage: number,
    currentWeapon: string,
    bombs: number,
    lives: number,
    score: number,
    bossActive: boolean
  }
}
```

---

## Weapon Types

- `M` - Machine Gun (default)
- `S` - Spread/Shotgun
- `L` - Laser
- `F` - Flame Thrower
- `X` - Bomb Launcher
- `R` - Rapid Fire
- `B` - Barrier (activates shield)
- `C` - Cure (reduces infection)

---

## Enemy Types

- `soldier` - Basic military personnel
- `spider_bot` - Mechanical spider enemy
- `zombie` - Infected undead
- `parasite_bug` - Flying parasite carrier
- `whisperer` - Silent melee enemy

---

## Boss Types

- `boss1_heli` - Infected Helicopter (Stage 1)
- `boss2_spider_tank` - Swamp Monster (Stage 2)
- `boss3_flesh_mass` - Factory Overlord (Stage 3)
- `boss4_twin_crushers` - Hive Queen (Stage 4)
- `boss5_heart` - Final Parasite Heart (Stage 5)

---

## Infection Stages

- `CLEAN` - No infection (0-20%)
- `STAGE_1` - Minor visual effects (20-40%)
- `STAGE_2` - Moderate hallucinations (40-60%)
- `STAGE_3` - Severe distortions (60-80%)
- `STAGE_4` - Critical condition (80-99%)
- `TRANSFORMED` - Full transformation (100%)

