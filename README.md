# CONTRA - Gesture Controlled Horror Action Game

A modern reimagining of the classic Contra game with gesture-based controls and horror elements.

## Features

- 🎮 **Gesture Controls**: Use hand gestures to control the player
- 🦠 **Infection System**: Progressive parasite infection mechanic
- 👾 **Multiple Enemies**: Soldiers, spiders, whisperers, zombies, and more
- 👹 **Epic Boss Battles**: 5 unique bosses with special mechanics
- 🎵 **Dynamic Audio**: Event-driven sound system with SFX pooling
- 🏆 **Leaderboards**: Track high scores and achievements
- 🌐 **Real-time Multiplayer**: WebSocket-based gameplay
- 📱 **Responsive Design**: Works on desktop and mobile

## Tech Stack

### Backend
- **Python 3.12+**
- **Flask** - Web framework
- **Flask-SocketIO** - Real-time communication
- **MediaPipe** - Hand tracking (server-side processing)
- **SQLAlchemy** - Database ORM (configurable for SQLite/PostgreSQL/MySQL)

### Frontend
- **HTML5 Canvas** - Game rendering
- **WebRTC** - Camera access
- **MediaPipe Hands** - Client-side gesture detection
- **Socket.IO** - Real-time communication
- **CSS3** - Styling with dark theme

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd contra-gesture-game
   ```

2. **Install Python dependencies**
   ```bash
   pip install flask flask-socketio flask-cors python-dotenv sqlalchemy
   ```

3. **Install MediaPipe**
   ```bash
   pip install mediapipe
   ```

4. **Install Node.js dependencies** (for frontend development)
   ```bash
   # No Node.js dependencies required - pure HTML/CSS/JS
   ```

## Configuration

1. **Environment Variables**
   Create a `.env` file in the root directory:
   ```env
   SECRET_KEY=your-secret-key-here
   DEBUG=true
   HOST=0.0.0.0
   PORT=5000

   # Database Configuration
   DB_TYPE=sqlite
   DB_USER=contra_user
   DB_PASSWORD=contra_pass
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=contra_db

   # Game Settings
   MAX_PLAYERS=4
   GAME_FPS=60
   GESTURE_SENSITIVITY=0.7
   ```

2. **Database Setup**
   The application will automatically create database tables on first run.

## Running the Game

1. **Start the server**
   ```bash
   python backend/app.py
   ```

2. **Open your browser**
   Navigate to `http://localhost:5000`

3. **Grant camera permissions**
   Allow camera access for gesture controls

## Controls

### Gesture Controls
- 🖐️ **Open Hand**: Select/Confirm
- ✊ **Fist**: Cancel/Back
- 👉 **Point Right**: Move Right
- 👈 **Point Left**: Move Left
- 🤏 **Pinch**: Shoot
- 👐 **Spread**: Jump
- 👍 **Thumbs Up**: Special Action

### Keyboard Fallback
- **WASD** or **Arrow Keys**: Movement
- **Space**: Jump
- **Z/X**: Shoot
- **C**: Bomb
- **Escape**: Pause

## Game Mechanics

### Infection System
- Player accumulates infection over time
- Higher infection levels cause visual distortions
- Can be cured by collecting medicine items
- Game over if infection reaches 100%

### Stages
1. **City Ruins** - Urban warfare
2. **Laboratory** - Scientific horror
3. **Swamp** - Environmental hazards
4. **Factory** - Industrial nightmare
5. **Hive** - Final confrontation

### Weapons
- **Pistol**: Basic firearm
- **Rifle**: Rapid fire
- **Shotgun**: Close range power
- **Machine Gun**: High capacity
- **Flamethrower**: Area damage
- **Laser**: Piercing shots

## API Endpoints

### Game Routes
- `GET /api/game/state` - Get current game state
- `POST /api/game/start` - Start new game
- `POST /api/game/pause` - Pause/resume game

### Gesture Routes
- `POST /api/gesture/calibrate` - Calibrate gesture controls
- `GET /api/gesture/status` - Get gesture recognition status

### Score Routes
- `GET /api/score/leaderboard` - Get leaderboard
- `POST /api/score/submit` - Submit score
- `GET /api/score/user/:id` - Get user scores

## WebSocket Events

### Client → Server
- `player_command` - Send player input
- `gesture_input` - Send gesture data
- `join_game` - Join game session

### Server → Client
- `game_state` - Game state update
- `player_update` - Player-specific updates
- `game_event` - Game events (hits, deaths, etc.)

## Development

### Project Structure
```
contra-gesture-game/
├── backend/
│   ├── app.py              # Flask application entry point
│   ├── models/             # Database models
│   ├── core/               # Game engine core
│   ├── player/             # Player mechanics
│   ├── gesture/            # Gesture recognition
│   ├── weapons/            # Weapon systems
│   ├── enemies/            # Enemy AI
│   ├── bosses/             # Boss mechanics
│   ├── stages/             # Stage management
│   ├── audio/              # Audio system
│   └── api/                # REST API routes
├── frontend/
│   ├── templates/          # HTML templates
│   ├── static/
│   │   ├── css/           # Stylesheets
│   │   └── js/            # JavaScript files
│   └── ...
├── .env                    # Environment configuration
└── README.md              # This file
```

### Adding New Features

1. **New Enemy Type**
   - Add class in `backend/enemies/`
   - Register in `enemy_spawner.py`
   - Add sprites and sounds

2. **New Weapon**
   - Create weapon class in `backend/weapons/`
   - Add to `weapon_factory.py`
   - Update frontend HUD

3. **New Stage**
   - Create stage class in `backend/stages/`
   - Add to `stage_manager.py`
   - Design level layout

## Troubleshooting

### Camera Issues
- Ensure HTTPS for camera access in production
- Check browser permissions
- Try different browsers (Chrome recommended)

### Performance Issues
- Lower game resolution in options
- Disable V-sync if experiencing lag
- Close other applications using camera

### Gesture Recognition Problems
- Ensure good lighting
- Position hand clearly in camera view
- Recalibrate gestures in options menu

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is for educational purposes. Contra is a trademark of Konami.

## Credits

- **Original Game**: Konami - Contra (1987)
- **Hand Tracking**: Google MediaPipe
- **Web Framework**: Flask
- **Real-time Comm**: Socket.IO
- **Icons**: Various free icon sets

---

**Enjoy the game! Use gestures to fight the infection! 🖐️⚔️🦠**