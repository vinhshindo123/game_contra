"""
API module for CONTRA: HỒNG THỦY KÝ SINH.
REST API and WebSocket endpoints for game communication.
"""

from backend.api.routes_game import game_bp
from backend.api.routes_gesture import gesture_bp
from backend.api.routes_score import score_bp
from backend.api.socket_handlers import register_socket_handlers

__all__ = [
    "game_bp",
    "gesture_bp",
    "score_bp",
    "register_socket_handlers",
]