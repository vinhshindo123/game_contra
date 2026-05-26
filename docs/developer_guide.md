# CONTRA: HỒNG THỦY KÝ SINH - Developer Guide

## Project Structure

```
Tech_Midterm/
├── backend/                    # Python Flask server
│   ├── core/                   # Core game systems
│   │   ├── game_manager.py    # Main game orchestration
│   │   ├── game_loop.py       # Game loop and update system
│   │   ├── event_system.py    # Event dispatcher
│   │   └── state_machine.py   # Game state machine
│   ├── player/                 # Player systems
│   │   ├── player.py          # Player character
│   │   ├── player_controller.py  # Input handling
│   │   ├── player_weapon.py   # Weapon management
│   │   └── player_parasite.py # Infection system
│   ├── enemies/                # Enemy systems
│   │   ├── enemy_base.py
│   │   ├── enemy_spawner.py
│   │   └── enemy_*.py         # Specific enemy types
│   ├── bosses/                 # Boss systems
│   │   ├── boss_base.py
│   │   ├── boss_spawner.py
│   │   └── boss*.py           # 5 different bosses
│   ├── weapons/                # Weapon systems
│   │   ├── bullet.py
│   │   ├── weapon_base.py
│   │   └── weapon_*.py
│   ├── items/                  # Item system
│   │   ├── item_base.py
│   │   ├── item_spawner.py
│   │   └── item_*.py
│   ├── stages/                 # Level system
│   │   ├── stage_base.py
│   │   ├── stage_manager.py
│   │   └── stage*.py          # 5 stages
│   ├── effects/                # Visual effects
│   │   ├── blood_splatter.py
│   │   ├── screen_glitch.py
│   │   ├── parasite_overlay.py
│   │   └── jumpscare.py
│   ├── gesture/                # Hand gesture recognition
│   │   ├── gesture_detector.py
│   │   ├── gesture_classifier.py
│   │   ├── mediapipe_detector.py
│   │   └── gesture_*.py
│   ├── audio/                  # Audio system
│   │   ├── audio_manager.py
│   │   ├── music_player.py
│   │   └── sfx_player.py
│   ├── renderer/               # Game rendering
│   │   ├── game_renderer.py
│   │   ├── sprite_renderer.py
│   │   ├── camera.py
│   │   └── animation_controller.py
│   ├── api/                    # WebSocket handlers
│   │   ├── socket_handlers.py
│   │   ├── routes_*.py
│   │   └── __init__.py
│   ├── models/                 # Database models
│   │   ├── user.py
│   │   ├── score.py
│   │   └── database.py
│   ├── utils/                  # Utilities
│   │   ├── collision.py
│   │   ├── vector_math.py
│   │   ├── logger.py
│   │   └── helpers.py
│   ├── app.py                  # Flask app
│   ├── config.py               # Configuration
│   └── requirements.txt        # Python dependencies
│
├── frontend/                   # Web frontend
│   ├── static/
│   │   ├── js/
│   │   │   ├── game-client.js      # Main game client
│   │   │   ├── game-config.js      # Configuration constants
│   │   │   ├── game-engine.js      # Game state & logic
│   │   │   ├── game-sprites.js     # Sprite manager
│   │   │   ├── game-render.js      # Rendering engine
│   │   │   ├── ui.js               # UI controller
│   │   │   ├── hud.js              # HUD manager
│   │   │   ├── gesture_capture.js  # Gesture input
│   │   │   └── horror-effects.js   # Glitch/jumpscare
│   │   ├── css/
│   │   │   ├── game.css            # Game canvas styling
│   │   │   ├── menu.css
│   │   │   ├── hud.css             # HUD styling
│   │   │   └── effects.css
│   │   └── assets/
│   │       ├── sprites/
│   │       ├── backgrounds/
│   │       ├── ui/
│   │       └── audio/
│   ├── templates/
│   │   ├── game.html           # Main game page
│   │   ├── menu.html
│   │   └── score.html
│   └── package.json
│
├── docs/
│   ├── api_reference.md        # WebSocket API documentation
│   ├── developer_guide.md      # This file
│   └── story.md                # Game story
│
├── scripts/
│   ├── setup.sh
│   └── run_dev.sh
│
└── README.md
```

## Game Flow

### Initialization
1. Player loads `/menu` (Flask route renders menu.html)
2. Selects character and stage
3. Browser navigates to `/game?stage=1`
4. game.html loads and initializes GameClient

### Game Client Initialization
```javascript
// game-client.js
new GameClient()
  ├── GameState()           // Create game state
  ├── SpriteManager()        // Load all sprites
  ├── RenderEngine()         // Setup canvas rendering
  ├── HUDManager()          // Initialize HUD
  ├── showLoadingScreen()    // Display loading UI
  ├── connectServer()        // Establish WebSocket connection
  ├── hideLoadingScreen()
  ├── showStageIntro()       // Display story intro
  └── startGame()            // Begin game loop
```

### Game Loop (60 FPS)
```
requestAnimationFrame(loop)
├── Update gameState (local logic)
│   └── gameState.update(dt)
├── Send input to server
│   └── socket.emit('player_action', input)
├── Wait for game_state from server
│   └── socket.on('game_state', data)
│       └── Merge server state into gameState
├── Render frame
│   └── renderEngine.render()
│       ├── Clear canvas
│       ├── Draw background
│       ├── Draw game world (with camera)
│       ├── Draw HUD
│       └── Draw effects
└── Update HUD display
    └── hudManager.update()
```

### Server-Side Game Loop
```python
# backend/api/socket_handlers.py
def game_loop_tick():
    # Update all systems
    player.apply_gravity(dt)
    player.update(dt)
    player_parasite.update(dt)
    camera.follow(player)
    stage.update(dt, player)
    enemy_spawner.update(dt, player)
    bullet_manager.update(dt)
    item_spawner.update(dt, player)
    
    # Check collisions
    # Check win/lose conditions
    
    # Build and send game state
    game_state = _build_game_state()
    socketio.emit('game_state', game_state)
```

## Data Flow

### Frontend → Server
1. **Input Capture**: game-client.js captures keyboard/mouse input
2. **Local Update**: Updates gameState for responsive feel
3. **Send to Server**: `socket.emit('player_action', ...)`
4. **Server Processing**: Updates backend player position, weapons, etc.

### Server → Frontend
1. **Server Simulation**: Backend updates all entities
2. **Build State**: `_build_game_state()` serializes everything
3. **Broadcast**: `socketio.emit('game_state', state)` (60 FPS)
4. **Frontend Merge**: Normalizes server data into gameState
5. **Render**: RenderEngine draws the frame

## Key Classes

### GameState (game-engine.js)
Maintains complete game state on frontend:
- `player`: Player object with position, animation, weapons
- `enemies`: Array of active enemies
- `bullets`: Active projectiles
- `items`: Collectible items
- `boss`: Current boss (if any)
- `camera`: Camera position and shake
- `hud`: HUD data (health, infection, score)
- `particleSystem`: Particle effects

**Key Methods:**
- `update(dt)` - Update frame logic
- `spawnEnemy(type, x, y)` - Create enemy
- `fireWeapon()` - Handle shooting

### RenderEngine (game-render.js)
Handles all canvas drawing:
- `render()` - Main render function
- `renderBackground()` - Parallax background
- `renderPlayer()` - Player sprite/fallback
- `renderEnemies()` - Enemy sprites
- `renderBullets()` - Projectiles
- `renderBoss()` - Boss sprite
- `renderHUD()` - UI overlays

### Player (backend/player/player.py)
Server-side player logic:
- Position, velocity, physics
- Health and lives (classic Contra: 1 hit)
- Infection/parasite level (0-100)
- Weapon inventory (max 2 active)
- Animations and state

**Key Methods:**
- `update(dt)` - Physics and animation
- `take_damage(source)` - Handle hits
- `add_infection(amount)` - Parasite exposure
- `to_dict()` - Serialize for network

## Configuration

### Frontend Constants (game-config.js)
```javascript
const VW = 426;           // Virtual width
const VH = 240;           // Virtual height
const GROUND_Y = 168;     // Ground level

const STAGE_CONFIG = {
    1: { /* Stage 1 settings */ },
    // ... 5 stages
};

const ENEMY_TYPES = {
    soldier: { ... },
    // ... all enemy types
};

const WEAPON_DATA = {
    M: { /* Machine Gun */ },
    // ... all weapons
};
```

### Backend Config (config.py)
```python
VIRTUAL_WIDTH = 426
VIRTUAL_HEIGHT = 240
TARGET_FPS = 60
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
SCREEN_SCALE = 3

PLAYER_MAX_HEALTH = 100
PLAYER_MOVE_SPEED = 150
PLAYER_JUMP_FORCE = 400
PLAYER_GRAVITY = 800
```

## WebSocket Communication

### Connection Flow
```javascript
// frontend/static/js/game-client.js
const socket = io(window.location.origin, { 
    transports: ['websocket', 'polling']
});

// Register handlers
socket.on('connect', () => {
    emit('start_game', { difficulty: 'NORMAL', stage_id: 1 })
});

socket.on('game_state', (data) => {
    // Merge server data into gameState
    normalizePlayerData(data.player);
    updateEnemies(data.enemies);
    // ... etc
});
```

### Server Setup
```python
# backend/app.py
socketio = SocketIO(app, cors_allowed_origins="*")
register_socket_handlers(socketio)

# Runs game loop in background thread
_start_game_loop()

socketio.run(app, host='0.0.0.0', port=5000)
```

## Common Tasks

### Adding a New Enemy Type

1. **Create enemy class** (backend/enemies/enemy_*.py):
```python
class EnemySpider(EnemyBase):
    def __init__(self, x: float, y: float):
        super().__init__(x, y, width=32, height=32)
        self.name = "Spider Bot"
        self.hp = 50
        self.speed = 100
```

2. **Add to enemy spawner** (backend/enemies/enemy_spawner.py):
```python
self.enemy_types['spider'] = EnemySpider
```

3. **Add sprites** (frontend static/assets/sprites/enemies/):
```
enemy_spider.png  (sprite sheet)
```

4. **Reference in game-config.js**:
```javascript
ENEMY_TYPES.spider = {
    name: 'Spider Bot',
    sprite: 'enemy_spider',
    // ...
};
```

### Adding a New Weapon

1. **Create weapon class** (backend/weapons/weapon_*.py)
2. **Register in weapon data** (backend/weapons/weapon_data.py)
3. **Add UI icon** (frontend static/assets/ui/)
4. **Update WEAPON_DATA** (frontend game-config.js)

### Adding a New Stage

1. **Create stage class** (backend/stages/stage*.py)
2. **Add background image** (frontend assets/backgrounds/)
3. **Define hazards and platforms** in stage config
4. **Add STAGE_CONFIG entry** (frontend game-config.js)
5. **Create boss for stage** (backend/bosses/boss*.py)

## Testing

### Backend Testing
```bash
cd backend
python -m pytest tests/
```

### Frontend Testing
- Open browser console (F12)
- Run game: `http://localhost:5000/game?stage=1`
- Check console for errors

### WebSocket Testing
```javascript
// In browser console
GAME.getState().player  // View current player state
GAME.getClient().socket.emit('test_message', {})
```

## Performance Optimization

### Frontend
- Use object pooling for particles/bullets
- Lazy-load sprites
- Batch canvas rendering
- Use requestAnimationFrame

### Backend
- Fixed timestep game loop
- Object pooling for enemies
- Efficient collision detection
- Limit number of active objects

### Network
- Compress game_state JSON
- Only send delta updates when needed
- Reduce FPS during low network conditions

## Debugging

### Frontend Debug Mode
```javascript
// In game-render.js
this.debugMode = true;  // Shows collision boxes, hitboxes
```

### Backend Logging
```python
import logging
logger = logging.getLogger(__name__)
logger.info("Game started")
logger.debug(f"Player: {player.x}, {player.y}")
logger.error("Critical error occurred")
```

### Network Monitoring
- Open DevTools Network tab
- Look for WebSocket messages
- Check game_state JSON size
- Monitor latency

## Common Issues

### Player Not Showing
**Cause**: Server not sending player data in game_state
**Fix**: Check `_build_game_state()` returns player dict

### Jerky Movement
**Cause**: Network latency or frame drops
**Fix**: Check WebSocket latency, optimize rendering

### Infection Not Updating
**Cause**: Server not sending hud.infection_percentage
**Fix**: Ensure player.infection is being serialized

### Assets Not Loading
**Cause**: Wrong sprite paths
**Fix**: Check SPRITE_PATHS in config, verify file names

