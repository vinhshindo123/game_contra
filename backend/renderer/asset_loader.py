"""
Asset Loader for CONTRA: HỒNG THỦY KÝ SINH.
Manages loading, caching, and validating game assets.
"""

import logging
import json
import os
from typing import Any, Dict, List, Optional, Set

from backend.config import (
    SPRITE_PATHS,
    BACKGROUND_PATHS,
    UI_PATHS,
    SPRITE_FRAME_DATA,
)

logger = logging.getLogger(__name__)


class AssetLoader:
    """
    Loads and manages game assets.
    
    Features:
    - Load asset manifest
    - Validate that all required assets exist
    - Lazy loading with caching
    - Asset metadata management
    - Missing asset fallbacks
    """
    
    def __init__(self, manifest_path: Optional[str] = None) -> None:
        self._manifest_path = manifest_path or "backend/assets/manifest.json"
        self._manifest: Dict[str, Any] = {}
        self._loaded: bool = False
        
        # Asset caches
        self._sprite_cache: Dict[str, Any] = {}
        self._background_cache: Dict[str, Any] = {}
        self._audio_cache: Dict[str, Any] = {}
        
        # Missing assets tracking
        self._missing_assets: Set[str] = set()
        
        logger.info("AssetLoader initialized")
    
    def load_manifest(self) -> bool:
        """
        Load the asset manifest file.
        
        Returns:
            True if manifest loaded successfully
        """
        try:
            if os.path.exists(self._manifest_path):
                with open(self._manifest_path, 'r', encoding='utf-8') as f:
                    self._manifest = json.load(f)
                self._loaded = True
                logger.info(f"Manifest loaded: {len(self._manifest)} entries")
                return True
            else:
                logger.warning(f"Manifest not found at {self._manifest_path}")
                return False
        except Exception as e:
            logger.error(f"Failed to load manifest: {e}")
            return False
    
    def validate_assets(self) -> Dict[str, Any]:
        """
        Validate that all required assets exist on disk.
        
        Returns:
            Dict with validation results
        """
        results = {
            "total": 0,
            "found": 0,
            "missing": 0,
            "missing_list": [],
        }
        
        all_paths = {}
        all_paths.update(SPRITE_PATHS)
        all_paths.update(BACKGROUND_PATHS)
        all_paths.update(UI_PATHS)
        
        for key, path in all_paths.items():
            results["total"] += 1
            
            if os.path.exists(path):
                results["found"] += 1
            else:
                results["missing"] += 1
                results["missing_list"].append({"key": key, "path": path})
                self._missing_assets.add(key)
                logger.warning(f"Missing asset: {key} → {path}")
        
        if results["missing"] > 0:
            logger.warning(
                f"Asset validation: {results['found']}/{results['total']} found, "
                f"{results['missing']} missing"
            )
        else:
            logger.info(f"All {results['total']} assets validated successfully!")
        
        return results
    
    def get_sprite_path(self, key: str) -> Optional[str]:
        """
        Get the file path for a sprite asset.
        
        Args:
            key: Sprite identifier
            
        Returns:
            File path or None if not found
        """
        path = SPRITE_PATHS.get(key)
        if not path:
            self._missing_assets.add(key)
            logger.debug(f"Sprite not found: {key}")
        return path
    
    def get_background_path(self, key: str) -> Optional[str]:
        """Get file path for a background asset."""
        path = BACKGROUND_PATHS.get(key)
        if not path:
            self._missing_assets.add(key)
        return path
    
    def get_ui_path(self, key: str) -> Optional[str]:
        """Get file path for a UI asset."""
        path = UI_PATHS.get(key)
        if not path:
            self._missing_assets.add(key)
        return path
    
    def get_frame_data(self, key: str) -> dict:
        """
        Get frame data for a sprite animation.
        
        Args:
            key: Sprite animation key
            
        Returns:
            Dict with frames, width, height, fps
        """
        return SPRITE_FRAME_DATA.get(key, {"frames": 1, "width": 32, "height": 32, "fps": 1})
    
    def get_missing_assets(self) -> List[str]:
        """Get list of missing asset keys."""
        return list(self._missing_assets)
    
    def clear_missing_list(self) -> None:
        """Clear the missing assets tracking list."""
        self._missing_assets.clear()
    
    def get_manifest(self) -> Dict[str, Any]:
        """Get the loaded manifest."""
        return self._manifest
    
    def is_loaded(self) -> bool:
        """Check if manifest is loaded."""
        return self._loaded
    
    def get_all_sprite_keys(self) -> List[str]:
        """Get all sprite asset keys."""
        return list(SPRITE_PATHS.keys())
    
    def get_all_background_keys(self) -> List[str]:
        """Get all background asset keys."""
        return list(BACKGROUND_PATHS.keys())
    
    def get_all_ui_keys(self) -> List[str]:
        """Get all UI asset keys."""
        return list(UI_PATHS.keys())
    
    def get_stats(self) -> dict:
        """Get asset statistics."""
        return {
            "manifest_loaded": self._loaded,
            "total_sprites": len(SPRITE_PATHS),
            "total_backgrounds": len(BACKGROUND_PATHS),
            "total_ui": len(UI_PATHS),
            "missing_assets": len(self._missing_assets),
            "cached_sprites": len(self._sprite_cache),
        }
    
    def reset(self) -> None:
        """Reset asset loader caches."""
        self._sprite_cache.clear()
        self._background_cache.clear()
        self._audio_cache.clear()
        self._missing_assets.clear()
        logger.debug("AssetLoader reset")