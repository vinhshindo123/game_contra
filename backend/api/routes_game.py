"""
Game API Routes for CONTRA: HỒNG THỦY KÝ SINH.
Endpoints for game control: start, pause, resume, restart, state.
"""

import logging
from flask import Blueprint, request, jsonify, session

from backend.config import Difficulty, StageID
from backend.core.event_system import EventSystem, GameEvent
from backend.core.game_manager import GameManager

logger = logging.getLogger(__name__)

game_bp = Blueprint("game", __name__, url_prefix="/api/game")


def _get_game_manager() -> GameManager:
    """Get the singleton GameManager instance."""
    return GameManager()


def _get_events() -> EventSystem:
    """Get the singleton EventSystem instance."""
    return EventSystem()


# ==================== GAME CONTROL ====================


@game_bp.route("/start", methods=["POST"])
def start_game():
    """
    Start a new game.

    Request body (optional):
    {
        "difficulty": "NORMAL"  // EASY, NORMAL, HARD, NIGHTMARE
    }

    Response:
    {
        "success": true,
        "data": { game state dict }
    }
    """
    try:
        data = request.get_json() or {}
        difficulty_str = data.get("difficulty", "NORMAL").upper()

        try:
            difficulty = Difficulty[difficulty_str]
        except KeyError:
            return jsonify({"success": False, "error": f"Invalid difficulty: {difficulty_str}"}), 400

        gm = _get_game_manager()
        gm.start_new_game(difficulty)

        logger.info(f"New game started: difficulty={difficulty.name}")

        return jsonify({
            "success": True,
            "data": gm.get_game_state_dict(),
            "message": f"Game started on {difficulty.name} difficulty"
        }), 200

    except Exception as e:
        logger.error(f"Error starting game: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


@game_bp.route("/continue", methods=["POST"])
def continue_game():
    """
    Continue from last checkpoint.

    Response:
    {
        "success": true,
        "data": { game state dict }
    }
    """
    try:
        gm = _get_game_manager()
        success = gm.continue_game()

        if success:
            return jsonify({
                "success": True,
                "data": gm.get_game_state_dict(),
                "message": "Game continued from checkpoint"
            }), 200
        else:
            return jsonify({
                "success": False,
                "error": "No checkpoint found. Start a new game."
            }), 404

    except Exception as e:
        logger.error(f"Error continuing game: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


@game_bp.route("/pause", methods=["POST"])
def pause_game():
    """Pause the current game."""
    try:
        gm = _get_game_manager()
        gm.pause()

        return jsonify({
            "success": True,
            "message": "Game paused"
        }), 200

    except Exception as e:
        logger.error(f"Error pausing game: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


@game_bp.route("/resume", methods=["POST"])
def resume_game():
    """Resume the paused game."""
    try:
        gm = _get_game_manager()
        gm.resume()

        return jsonify({
            "success": True,
            "message": "Game resumed"
        }), 200

    except Exception as e:
        logger.error(f"Error resuming game: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


@game_bp.route("/restart", methods=["POST"])
def restart_game():
    """Restart the game from beginning."""
    try:
        gm = _get_game_manager()
        gm.restart()

        return jsonify({
            "success": True,
            "data": gm.get_game_state_dict(),
            "message": "Game restarted"
        }), 200

    except Exception as e:
        logger.error(f"Error restarting game: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


@game_bp.route("/quit", methods=["POST"])
def quit_game():
    """Quit to main menu."""
    try:
        events = _get_events()
        events.emit(GameEvent.GAME_QUIT)

        return jsonify({
            "success": True,
            "message": "Returning to main menu"
        }), 200

    except Exception as e:
        logger.error(f"Error quitting game: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


# ==================== GAME STATE ====================


@game_bp.route("/state", methods=["GET"])
def get_game_state():
    """
    Get current game state.

    Response:
    {
        "success": true,
        "data": {
            "state": "PLAYING",
            "stage": 1,
            "score": 1500,
            "lives": 3,
            "difficulty": "NORMAL",
            "is_boss_fight": false,
            "stages_completed": 0,
            "play_time": 125.5
        }
    }
    """
    try:
        gm = _get_game_manager()

        return jsonify({
            "success": True,
            "data": gm.get_game_state_dict()
        }), 200

    except Exception as e:
        logger.error(f"Error getting game state: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


@game_bp.route("/player", methods=["GET"])
def get_player_state():
    """
    Get current player state.

    Response:
    {
        "success": true,
        "data": { player state dict }
    }
    """
    try:
        # Player state is sent via WebSocket in real-time
        # This endpoint provides a snapshot
        return jsonify({
            "success": True,
            "message": "Player state available via WebSocket at /ws/game",
            "data": {}
        }), 200

    except Exception as e:
        logger.error(f"Error getting player state: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


# ==================== STAGE CONTROL ====================


@game_bp.route("/stage/load", methods=["POST"])
def load_stage():
    """
    Load a specific stage.

    Request body:
    {
        "stage_id": 1  // 1-5
    }

    Response:
    {
        "success": true,
        "data": { stage info }
    }
    """
    try:
        data = request.get_json() or {}
        stage_id = data.get("stage_id", 1)

        try:
            stage = StageID(stage_id)
        except ValueError:
            return jsonify({"success": False, "error": f"Invalid stage ID: {stage_id}"}), 400

        gm = _get_game_manager()
        gm.load_stage(stage)

        return jsonify({
            "success": True,
            "data": gm.get_game_state_dict(),
            "message": f"Stage {stage_id} loaded"
        }), 200

    except Exception as e:
        logger.error(f"Error loading stage: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


@game_bp.route("/stage/complete", methods=["POST"])
def complete_stage():
    """Mark current stage as completed and advance to next."""
    try:
        gm = _get_game_manager()
        gm.complete_stage()

        return jsonify({
            "success": True,
            "data": gm.get_game_state_dict(),
            "message": "Stage completed!"
        }), 200

    except Exception as e:
        logger.error(f"Error completing stage: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


@game_bp.route("/stage/select", methods=["GET"])
def get_stage_select_info():
    """
    Get stage selection info (which stages are unlocked/completed).

    Response:
    {
        "success": true,
        "data": {
            "1": {"name": "...", "completed": true, "unlocked": true, "is_current": false},
            "2": {"name": "...", "completed": false, "unlocked": true, "is_current": true},
            ...
        }
    }
    """
    try:
        from backend.stages.stage_manager import StageManager
        sm = StageManager()

        return jsonify({
            "success": True,
            "data": sm.get_all_stage_info()
        }), 200

    except Exception as e:
        logger.error(f"Error getting stage info: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


# ==================== SETTINGS ====================


@game_bp.route("/settings", methods=["GET"])
def get_settings():
    """Get current game settings."""
    try:
        from backend.audio.audio_manager import AudioManager
        am = AudioManager()

        return jsonify({
            "success": True,
            "data": {
                "audio": am.get_status(),
                "difficulty": _get_game_manager().difficulty.name,
            }
        }), 200

    except Exception as e:
        logger.error(f"Error getting settings: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


@game_bp.route("/settings/audio", methods=["PUT"])
def update_audio_settings():
    """
    Update audio settings.

    Request body:
    {
        "master_volume": 0.8,
        "music_volume": 0.6,
        "sfx_volume": 0.8,
        "ambient_volume": 0.5
    }
    """
    try:
        data = request.get_json() or {}
        from backend.audio.audio_manager import AudioManager
        am = AudioManager()

        if "master_volume" in data:
            am.set_master_volume(data["master_volume"])
        if "music_volume" in data:
            am.set_music_volume(data["music_volume"])
        if "sfx_volume" in data:
            am.set_sfx_volume(data["sfx_volume"])
        if "ambient_volume" in data:
            am.set_ambient_volume(data["ambient_volume"])

        return jsonify({
            "success": True,
            "data": am.get_status(),
            "message": "Audio settings updated"
        }), 200

    except Exception as e:
        logger.error(f"Error updating audio settings: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


@game_bp.route("/settings/difficulty", methods=["PUT"])
def update_difficulty():
    """
    Update difficulty setting.

    Request body:
    {
        "difficulty": "HARD"
    }
    """
    try:
        data = request.get_json() or {}
        difficulty_str = data.get("difficulty", "NORMAL").upper()

        try:
            difficulty = Difficulty[difficulty_str]
        except KeyError:
            return jsonify({"success": False, "error": f"Invalid difficulty: {difficulty_str}"}), 400

        events = _get_events()
        events.emit(GameEvent.DIFFICULTY_CHANGED, difficulty=difficulty)

        return jsonify({
            "success": True,
            "message": f"Difficulty set to {difficulty.name}"
        }), 200

    except Exception as e:
        logger.error(f"Error updating difficulty: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500