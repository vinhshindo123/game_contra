"""
Score API Routes for CONTRA: HỒNG THỦY KÝ SINH.
Endpoints for score submission and leaderboard.
"""

import logging
from datetime import datetime
from flask import Blueprint, request, jsonify

from backend.core.game_manager import GameManager

logger = logging.getLogger(__name__)

score_bp = Blueprint("score", __name__, url_prefix="/api/score")

# In-memory leaderboard (thay thế bằng database khi cần)
_leaderboard = []


@score_bp.route("/submit", methods=["POST"])
def submit_score():
    """
    Submit a score to the leaderboard.

    Request body:
    {
        "player_name": "Player1",
        "score": 15000,
        "stage_reached": 3,
        "difficulty": "NORMAL",
        "infection_max": 45.5,
        "play_time": 320.0
    }

    Response:
    {
        "success": true,
        "data": { rank, total_entries }
    }
    """
    try:
        data = request.get_json() or {}

        player_name = data.get("player_name", "Unknown").strip()[:20]
        score = int(data.get("score", 0))
        stage_reached = int(data.get("stage_reached", 1))
        difficulty = data.get("difficulty", "NORMAL")
        infection_max = float(data.get("infection_max", 0))
        play_time = float(data.get("play_time", 0))

        if score <= 0:
            return jsonify({"success": False, "error": "Score must be positive"}), 400

        entry = {
            "player_name": player_name,
            "score": score,
            "stage_reached": stage_reached,
            "difficulty": difficulty,
            "infection_max": round(infection_max, 1),
            "play_time": round(play_time, 1),
            "date": datetime.now().isoformat(),
        }

        _leaderboard.append(entry)

        # Sort by score descending
        _leaderboard.sort(key=lambda x: x["score"], reverse=True)

        # Keep top 100
        while len(_leaderboard) > 100:
            _leaderboard.pop()

        # Find rank
        rank = _leaderboard.index(entry) + 1

        logger.info(
            f"Score submitted: {player_name} - {score} pts (stage {stage_reached}, rank #{rank})"
        )

        return jsonify({
            "success": True,
            "data": {
                "rank": rank,
                "total_entries": len(_leaderboard),
                "entry": entry,
            },
            "message": f"Score submitted! Rank: #{rank}"
        }), 200

    except Exception as e:
        logger.error(f"Error submitting score: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


@score_bp.route("/leaderboard", methods=["GET"])
def get_leaderboard():
    """
    Get the top scores leaderboard.

    Query params:
    - limit: Number of entries (default 10, max 50)
    - difficulty: Filter by difficulty (optional)

    Response:
    {
        "success": true,
        "data": {
            "entries": [ ... ],
            "total": 100
        }
    }
    """
    try:
        limit = request.args.get("limit", 10, type=int)
        difficulty = request.args.get("difficulty", None, type=str)

        limit = max(1, min(50, limit))

        filtered = _leaderboard
        if difficulty:
            filtered = [e for e in _leaderboard if e["difficulty"] == difficulty.upper()]

        entries = filtered[:limit]

        # Add rank
        for i, entry in enumerate(entries):
            entry["rank"] = i + 1

        return jsonify({
            "success": True,
            "data": {
                "entries": entries,
                "total": len(filtered),
                "displayed": len(entries),
            }
        }), 200

    except Exception as e:
        logger.error(f"Error getting leaderboard: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


@score_bp.route("/leaderboard/player/<player_name>", methods=["GET"])
def get_player_scores(player_name):
    """
    Get scores for a specific player.

    Response:
    {
        "success": true,
        "data": {
            "player_name": "...",
            "entries": [ ... ],
            "best_rank": 5
        }
    }
    """
    try:
        player_entries = [e for e in _leaderboard if e["player_name"].lower() == player_name.lower()]

        if not player_entries:
            return jsonify({
                "success": False,
                "error": f"No scores found for player: {player_name}"
            }), 404

        # Find best rank
        best_score = max(e["score"] for e in player_entries)
        best_rank = next(
            (i + 1 for i, e in enumerate(_leaderboard) if e["score"] == best_score),
            None
        )

        return jsonify({
            "success": True,
            "data": {
                "player_name": player_name,
                "entries": player_entries[:10],
                "total_games": len(player_entries),
                "best_score": best_score,
                "best_rank": best_rank,
            }
        }), 200

    except Exception as e:
        logger.error(f"Error getting player scores: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


@score_bp.route("/stats", methods=["GET"])
def get_score_stats():
    """
    Get leaderboard statistics.

    Response:
    {
        "success": true,
        "data": {
            "total_entries": 100,
            "top_score": 50000,
            "average_score": 12000,
            ...
        }
    }
    """
    try:
        if not _leaderboard:
            return jsonify({
                "success": True,
                "data": {
                    "total_entries": 0,
                    "message": "No scores yet. Be the first!"
                }
            }), 200

        scores = [e["score"] for e in _leaderboard]
        stages = [e["stage_reached"] for e in _leaderboard]

        return jsonify({
            "success": True,
            "data": {
                "total_entries": len(_leaderboard),
                "top_score": max(scores),
                "average_score": round(sum(scores) / len(scores), 0),
                "highest_stage": max(stages),
                "players": len(set(e["player_name"] for e in _leaderboard)),
            }
        }), 200

    except Exception as e:
        logger.error(f"Error getting stats: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


@score_bp.route("/clear", methods=["POST"])
def clear_leaderboard():
    """Clear the leaderboard (admin only)."""
    global _leaderboard
    try:
        count = len(_leaderboard)
        _leaderboard = []
        logger.warning(f"Leaderboard cleared ({count} entries removed)")

        return jsonify({
            "success": True,
            "message": f"Leaderboard cleared ({count} entries)"
        }), 200

    except Exception as e:
        logger.error(f"Error clearing leaderboard: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500