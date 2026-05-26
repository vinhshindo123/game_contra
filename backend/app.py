"""
CONTRA: HỒNG THỦY KÝ SINH - Flask Application Entry Point.
Main server for the game backend.
"""

import logging
import os
import time
import sys
import atexit  # THÊM import atexit
from datetime import datetime

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO

# Ensure project root is on sys.path so backend package imports resolve correctly
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.config import (
    GAME_TITLE,
    GAME_TITLE_EN,
    GAME_VERSION,
    API_CORS_ORIGINS,
    TARGET_FPS,
)
from backend.core.event_system import EventSystem, GameEvent
from backend.core.game_manager import GameManager

# Import blueprints
from backend.api.routes_game import game_bp
from backend.api.routes_gesture import gesture_bp
from backend.api.routes_score import score_bp
from backend.api.socket_handlers import init_socket_events
from backend.api.routes_assets import assets_bp
from backend.test_gesture import get_recognizer, release_recognizer

# Import utilities
from backend.utils.logger import setup_logging

# ============================================================
# APP INITIALIZATION
# ============================================================

def init_gesture_detector():
    """Initialize and start gesture detector when server starts."""
    app_logger = logging.getLogger(__name__)
    try:
        recognizer = get_recognizer()
        app_logger.info("Gesture recognizer initialized on server startup")
    except Exception as e:
        app_logger.warning(f"Could not initialize gesture recognizer: {e}")

def cleanup_gesture_recognizer():
    """Cleanup gesture recognizer when app exits - ONLY ONCE."""
    logger = logging.getLogger(__name__)
    try:
        release_recognizer()
        logger.info("Gesture recognizer cleaned up on app exit")
    except Exception as e:
        logger.warning(f"Error cleaning up recognizer: {e}")

def create_app() -> Flask:
    """
    Create and configure the Flask application.

    Returns:
        Configured Flask app instance
    """
    backend_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(backend_dir)
    template_dir = os.path.join(project_dir, "frontend", "templates")
    static_dir = os.path.join(project_dir, "frontend", "static")

    app = Flask(
        __name__,
        template_folder=template_dir,
        static_folder=static_dir,
    )

    # Configuration
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "contra-parasite-deluge-secret-key-2024")
    app.config["DEBUG"] = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16MB max upload

    # CORS
    CORS(app, origins=API_CORS_ORIGINS)

    # Socket.IO
    socketio = SocketIO(
        app,
        cors_allowed_origins="*",
        async_mode="threading",
        ping_timeout=60,
        ping_interval=25,
    )

    # Setup logging
    setup_logging(app)

    # Register blueprints
    app.register_blueprint(game_bp)
    app.register_blueprint(gesture_bp)
    app.register_blueprint(score_bp)
    app.register_blueprint(assets_bp)

    # Initialize socket handlers
    init_socket_events(socketio)

    # Store socketio on app for access
    app.socketio = socketio

    logger = logging.getLogger(__name__)
    logger.info(f"{GAME_TITLE} v{GAME_VERSION} initialized")

    return app


# ============================================================
# ROUTES
# ============================================================

app = create_app()
with app.app_context():
    init_gesture_detector()

# ĐĂNG KÝ CLEANUP CHỈ MỘT LẦN KHI APP EXIT
atexit.register(cleanup_gesture_recognizer)

@app.route("/")
def index():
    """Trang chủ - Menu chính."""
    return render_template("index.html", game_title=GAME_TITLE, version=GAME_VERSION)


@app.route("/menu")
def menu():
    """Menu chính."""
    return render_template("menu.html", game_title=GAME_TITLE)


@app.route("/game")
def game():
    """Màn hình chơi game."""
    return render_template("game.html", game_title=GAME_TITLE)


@app.route("/stage-select")
def stage_select():
    """Màn hình chọn màn chơi."""
    return render_template("stage_select.html", game_title=GAME_TITLE)


@app.route("/settings")
def settings():
    """Màn hình cài đặt."""
    return render_template("settings.html", game_title=GAME_TITLE)


@app.route("/leaderboard")
def leaderboard():
    """Bảng xếp hạng."""
    return render_template("leaderboard.html", game_title=GAME_TITLE)


@app.route("/credits")
def credits():
    """Credits."""
    return render_template("credits.html", game_title=GAME_TITLE)


@app.route("/options")
def options():
    """Options page (redirect to settings)."""
    return render_template("options.html", game_title=GAME_TITLE)

@app.route("/assets-check")
def assets_check():
    """Trang kiểm tra assets."""
    return render_template("assets_check.html", game_title=GAME_TITLE)

@app.route("/test-player")
def test_player():
    return render_template("test_player.html")

# ============================================================
# HEALTH CHECK & API INFO
# ============================================================


@app.route("/api/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "ok",
        "game": GAME_TITLE_EN,
        "version": GAME_VERSION,
        "timestamp": datetime.now().isoformat(),
    }), 200


@app.route("/api/info", methods=["GET"])
def game_info():
    """Get game information."""
    return jsonify({
        "success": True,
        "data": {
            "title": GAME_TITLE,
            "title_en": GAME_TITLE_EN,
            "version": GAME_VERSION,
            "description": "Cơn hồng thủy không phải nước. Nó là thịt. Nó ở trong ngươi.",
            "description_en": "The flood is not water. It's flesh. It's inside you.",
            "genre": "Run & Gun / Horror / Gesture Control",
            "stages": 5,
            "weapons": 7,
            "features": [
                "Điều khiển bằng cử chỉ tay (2 tay)",
                "5 màn chơi với độ khó tăng dần",
                "Hệ thống nhiễm khuẩn kinh dị",
                "7 loại vũ khí + item đặc biệt",
                "5 boss khủng với nhiều phase",
                "Jump-scare và hiệu ứng kinh dị",
                "Pixel art 16-bit style",
            ],
        }
    }), 200


# ============================================================
# ERROR HANDLERS
# ============================================================


@app.errorhandler(404)
def not_found(error):
    """404 Not Found handler."""
    if request.path.startswith("/api/"):
        return jsonify({"success": False, "error": "Endpoint not found"}), 404
    return render_template("index.html"), 404


@app.errorhandler(500)
def internal_error(error):
    """500 Internal Server Error handler."""
    logger = logging.getLogger(__name__)
    logger.error(f"Internal server error: {error}", exc_info=True)
    if request.path.startswith("/api/"):
        return jsonify({"success": False, "error": "Internal server error"}), 500
    return render_template("index.html"), 500


# ============================================================
# GAME LOOP (Background Task)
# ============================================================

def background_game_loop():
    """
    Background game loop that sends frame updates to clients.
    Runs in a separate thread via Socket.IO background task.
    """
    frame_time = 1.0 / TARGET_FPS
    last_time = time.time()

    while True:
        current_time = time.time()
        delta_time = current_time - last_time
        last_time = current_time

        # Sleep to maintain target FPS
        elapsed = time.time() - current_time
        sleep_time = max(0, frame_time - elapsed)
        if app.socketio:
            app.socketio.sleep(sleep_time)
        else:
            time.sleep(sleep_time)


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    logger = logging.getLogger(__name__)

    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 5000))
    debug = False

    logger.info(f"Server starting on {host}:{port} (debug={debug})")
    logger.info(f"Game: {GAME_TITLE} v{GAME_VERSION}")

    if app.socketio:
        app.socketio.run(app, host=host, port=port, debug=debug, allow_unsafe_werkzeug=True)
    else:
        app.run(host=host, port=port, debug=debug)