"""
Asset Check API Routes for CONTRA: HỒNG THỦY KÝ SINH.
Endpoint to list and verify all game assets.
"""

import os
import logging
from flask import Blueprint, jsonify

from backend.config import (
    SPRITE_PATHS,
    BACKGROUND_PATHS,
    UI_PATHS,
    AUDIO_PATHS,
    ASSETS_BASE,
)

logger = logging.getLogger(__name__)

assets_bp = Blueprint("assets", __name__, url_prefix="/api/assets")


def _check_file(path: str) -> dict:
    """Check if a file exists and return its info."""
    full_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), path)
    exists = os.path.exists(full_path)
    size = os.path.getsize(full_path) if exists else 0
    return {
        "path": path,
        "exists": exists,
        "size_bytes": size,
        "size_kb": round(size / 1024, 1) if exists else 0,
    }


@assets_bp.route("/check", methods=["GET"])
def check_all_assets():
    """
    Check all game assets and return their status.
    
    Response:
    {
        "success": true,
        "data": {
            "sprites": { ... },
            "backgrounds": { ... },
            "ui": { ... },
            "audio": { ... },
            "summary": { ... }
        }
    }
    """
    try:
        sprites = {}
        for key, path in SPRITE_PATHS.items():
            sprites[key] = _check_file(path)
        
        backgrounds = {}
        for key, path in BACKGROUND_PATHS.items():
            backgrounds[key] = _check_file(path)
        
        ui = {}
        for key, path in UI_PATHS.items():
            ui[key] = _check_file(path)
        
        audio = {}
        for key, path in AUDIO_PATHS.items():
            audio[key] = _check_file(path)
        
        # Summary
        all_items = {**sprites, **backgrounds, **ui, **audio}
        total = len(all_items)
        found = sum(1 for v in all_items.values() if v["exists"])
        missing = total - found
        
        return jsonify({
            "success": True,
            "data": {
                "sprites": sprites,
                "backgrounds": backgrounds,
                "ui": ui,
                "audio": audio,
                "summary": {
                    "total": total,
                    "found": found,
                    "missing": missing,
                    "percentage": round(found / total * 100, 1) if total > 0 else 0,
                }
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error checking assets: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500


@assets_bp.route("/missing", methods=["GET"])
def get_missing_assets():
    """Get list of only missing assets."""
    try:
        missing = []
        all_paths = {**SPRITE_PATHS, **BACKGROUND_PATHS, **UI_PATHS, **AUDIO_PATHS}
        
        for key, path in all_paths.items():
            full_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), path)
            if not os.path.exists(full_path):
                missing.append({
                    "key": key,
                    "path": path,
                    "category": (
                        "sprite" if key in SPRITE_PATHS else
                        "background" if key in BACKGROUND_PATHS else
                        "ui" if key in UI_PATHS else
                        "audio"
                    )
                })
        
        return jsonify({
            "success": True,
            "data": {
                "missing_count": len(missing),
                "missing": missing,
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting missing assets: {e}", exc_info=True)
        return jsonify({"success": False, "error": str(e)}), 500