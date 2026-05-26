"""
Game Renderer for CONTRA: HỒNG THỦY KÝ SINH.
Orchestrates rendering of all game elements in the correct order.
"""

import logging
from typing import Dict, List, Optional
import math

from backend.config import (
    VIRTUAL_WIDTH,
    VIRTUAL_HEIGHT,
    BACKGROUND_PATHS,
    UI_PATHS,
)
from backend.renderer.sprite_renderer import SpriteRenderer
from backend.renderer.camera import Camera

logger = logging.getLogger(__name__)


class GameRenderer:
    """
    Main game renderer that coordinates drawing all game elements.
    
    Render order (z_index):
    - 0-9: Background layers (parallax)
    - 10-19: Stage hazards/environment
    - 20-29: Items on ground
    - 30-39: Enemies
    - 40-49: Bullets/projectiles
    - 50-59: Player
    - 60-69: Boss
    - 70-79: Effects (blood, particles)
    - 80-89: Screen effects (glitch, vignette)
    - 90-99: Parasite overlay
    - 100-109: HUD
    - 110-119: Hand guide overlay
    - 120+: Jump-scares (top)
    """
    
    # Z-index constants
    Z_BACKGROUND = 0
    Z_ENVIRONMENT = 10
    Z_ITEMS = 20
    Z_ENEMIES = 30
    Z_BULLETS = 40
    Z_PLAYER = 50
    Z_BOSS = 60
    Z_EFFECTS = 70
    Z_SCREEN_EFFECTS = 80
    Z_PARASITE_OVERLAY = 90
    Z_HUD = 100
    Z_HAND_GUIDE = 110
    Z_JUMPSCARE = 120
    
    def __init__(self) -> None:
        self._sprite_renderer = SpriteRenderer()
        self._camera: Optional[Camera] = None
        
        # Background cache
        self._background_layers: List[dict] = []
        self._current_background_key: str = ""
        
        logger.info("GameRenderer initialized")
    
    def set_camera(self, camera: Camera) -> None:
        """Set the camera reference."""
        self._camera = camera
    
    def render_frame(
        self,
        game_state: dict,
    ) -> List[dict]:
        """
        Render a complete game frame.
        
        Args:
            game_state: Dict containing all game state:
                - player: Player state dict
                - enemies: List of enemy state dicts
                - bullets: List of bullet state dicts
                - items: List of item state dicts
                - boss: Boss state dict (optional)
                - effects: Effects state dict
                - stage: Stage state dict
                - hud: HUD state dict
                - camera: Camera state dict
                
        Returns:
            List of draw calls sorted by z_index
        """
        self._sprite_renderer.begin_frame()
        
        # Get camera offset
        cam_x = game_state.get("camera", {}).get("x", 0)
        cam_y = game_state.get("camera", {}).get("y", 0)
        cam_zoom = game_state.get("camera", {}).get("zoom", 1.0)
        shake_x = game_state.get("camera", {}).get("shake_x", 0)
        shake_y = game_state.get("camera", {}).get("shake_y", 0)
        
        # Apply screen shake
        self._sprite_renderer.set_screen_shake(shake_x, shake_y)
        
        # 1. Background
        self._render_background(game_state, cam_x)
        
        # 2. Environment hazards
        self._render_environment(game_state, cam_x)
        
        # 3. Items
        self._render_items(game_state, cam_x)
        
        # 4. Enemies
        self._render_enemies(game_state, cam_x)
        
        # 5. Bullets
        self._render_bullets(game_state, cam_x)
        
        # 6. Player
        self._render_player(game_state, cam_x)
        
        # 7. Boss
        self._render_boss(game_state, cam_x)
        
        # 8. Effects (blood, death, particles)
        self._render_effects(game_state, cam_x)
        
        # 9. Screen effects (glitch, vignette)
        self._render_screen_effects(game_state)
        
        # 10. Parasite overlay
        self._render_parasite_overlay(game_state)
        
        # 11. HUD
        self._render_hud(game_state)
        
        # 12. Hand guide
        self._render_hand_guide(game_state)
        
        # 13. Jump-scare (topmost)
        self._render_jumpscare(game_state)
        
        # End frame
        draw_calls = self._sprite_renderer.end_frame()
        
        # Clear screen shake
        self._sprite_renderer.clear_screen_shake()
        
        return draw_calls
    
    # ==================== RENDER METHODS ====================
    
    def _render_background(self, state: dict, cam_x: float) -> None:
        """Render parallax background layers."""
        layers = state.get("stage", {}).get("background_layers", [])
        
        for i, layer in enumerate(layers):
            path = layer.get("path", "")
            scroll_speed = layer.get("scroll_speed", 0.5)
            alpha = layer.get("alpha", 1.0)
            
            # Parallax: background scrolls slower than foreground
            offset_x = -cam_x * scroll_speed
            x = offset_x % VIRTUAL_WIDTH
            
            self._sprite_renderer.draw_sprite(
                sprite_key=path,
                x=x,
                y=0,
                width=VIRTUAL_WIDTH,
                height=VIRTUAL_HEIGHT,
                alpha=alpha,
                z_index=self.Z_BACKGROUND + i,
            )
            
            # Draw second copy for seamless scrolling
            if x != 0:
                self._sprite_renderer.draw_sprite(
                    sprite_key=path,
                    x=x + VIRTUAL_WIDTH if x < 0 else x - VIRTUAL_WIDTH,
                    y=0,
                    width=VIRTUAL_WIDTH,
                    height=VIRTUAL_HEIGHT,
                    alpha=alpha,
                    z_index=self.Z_BACKGROUND + i,
                )
    
    def _render_environment(self, state: dict, cam_x: float) -> None:
        """Render environmental hazards."""
        hazards = state.get("stage", {}).get("hazards", [])
        
        for hazard in hazards:
            hx = hazard.get("x", 0) - cam_x
            hy = hazard.get("y", 0)
            hw = hazard.get("width", 50)
            hh = hazard.get("height", 50)
            
            # Only render if visible
            if hx + hw > 0 and hx < VIRTUAL_WIDTH:
                self._sprite_renderer.draw_rectangle(
                    x=hx, y=hy,
                    width=hw, height=hh,
                    color=hazard.get("color", "#ff6600"),
                    alpha=0.7,
                    z_index=self.Z_ENVIRONMENT,
                )
    
    def _render_items(self, state: dict, cam_x: float) -> None:
        """Render collectible items."""
        items = state.get("items", [])
        
        for item in items:
            ix = item.get("x", 0) - cam_x
            iy = item.get("y", 0)
            
            if 0 <= ix <= VIRTUAL_WIDTH:
                self._sprite_renderer.draw_sprite(
                    sprite_key=item.get("sprite_key", "item_m"),
                    x=ix - 16, y=iy - 16,
                    width=32, height=32,
                    alpha=item.get("alpha", 1.0),
                    z_index=self.Z_ITEMS,
                )
    
    def _render_enemies(self, state: dict, cam_x: float) -> None:
        """Render enemies."""
        enemies = state.get("enemies", [])
        
        for enemy in enemies:
            ex = enemy.get("x", 0) - cam_x
            ey = enemy.get("y", 0)
            
            if 0 <= ex <= VIRTUAL_WIDTH:
                flip = enemy.get("facing_right", True) == False
                
                self._sprite_renderer.draw_sprite(
                    sprite_key=enemy.get("sprite_key", "enemy_soldier"),
                    x=ex, y=ey,
                    width=enemy.get("width", 48),
                    height=enemy.get("height", 48),
                    flip_x=flip,
                    alpha=1.0 if enemy.get("is_alive", True) else 0.5,
                    z_index=self.Z_ENEMIES,
                )
    
    def _render_bullets(self, state: dict, cam_x: float) -> None:
        """Render bullets."""
        bullets = state.get("bullets", [])
        
        for bullet in bullets:
            bx = bullet.get("x", 0) - cam_x
            by = bullet.get("y", 0)
            
            if 0 <= bx <= VIRTUAL_WIDTH:
                color = "#ffff00" if bullet.get("owner") == "player" else "#ff4444"
                
                self._sprite_renderer.draw_rectangle(
                    x=bx - 2, y=by - 1,
                    width=bullet.get("width", 8),
                    height=bullet.get("height", 4),
                    color=color,
                    alpha=1.0,
                    z_index=self.Z_BULLETS,
                )
    
    def _render_player(self, state: dict, cam_x: float) -> None:
        """Render the player."""
        player = state.get("player", {})
        if not player:
            return
        
        px = player.get("x", 0) - cam_x
        py = player.get("y", 0)
        flip = player.get("facing", "RIGHT") == "LEFT"
        
        # Invincibility flash
        alpha = 1.0
        if player.get("is_invincible", False):
            import time
            alpha = 0.5 if int(time.time() * 10) % 2 == 0 else 1.0
        
        # Infection tint (stage 3 = red tint)
        tint = None
        if player.get("infection_stage", "CLEAN") == "STAGE_3":
            tint = "#ff000033"
        
        self._sprite_renderer.draw_sprite(
            sprite_key=player.get("sprite_key", "player_idle"),
            x=px, y=py,
            width=player.get("width", 64),
            height=player.get("height", 64),
            flip_x=flip,
            alpha=alpha,
            tint=tint,
            z_index=self.Z_PLAYER,
        )
    
    def _render_boss(self, state: dict, cam_x: float) -> None:
        """Render the boss."""
        boss = state.get("boss", {})
        if not boss or not boss.get("is_alive", False):
            return
        
        bx = boss.get("x", 0) - cam_x
        by = boss.get("y", 0)
        
        self._sprite_renderer.draw_sprite(
            sprite_key=boss.get("sprite_key", "boss1_heli"),
            x=bx, y=by,
            width=boss.get("width", 256),
            height=boss.get("height", 128),
            alpha=1.0,
            z_index=self.Z_BOSS,
        )
        
        # Weak point indicator
        if boss.get("weak_point_active", False):
            wx = boss.get("weak_point_x", 0) - cam_x
            wy = boss.get("weak_point_y", 0)
            ww = boss.get("weak_point_width", 40)
            wh = boss.get("weak_point_height", 40)
            
            import time
            pulse = (math.sin(time.time() * 5) + 1) / 2
            self._sprite_renderer.draw_rectangle(
                x=wx, y=wy,
                width=ww, height=wh,
                color="#ff0000",
                alpha=0.3 + pulse * 0.4,
                filled=False,
                z_index=self.Z_BOSS + 1,
            )
    
    def _render_effects(self, state: dict, cam_x: float) -> None:
        """Render particle effects (blood, death, etc.)."""
        effects = state.get("effects", {})
        
        # Blood particles
        for particle in effects.get("blood_particles", []):
            self._sprite_renderer.draw_particle(
                x=particle.get("x", 0) - cam_x,
                y=particle.get("y", 0),
                size=particle.get("size", 3),
                color=particle.get("color", "#8B0000"),
                alpha=particle.get("alpha", 1.0),
                z_index=self.Z_EFFECTS,
            )
        
        # Death effects
        for effect in effects.get("death_effects", []):
            if effect.get("type") == "pixel_shatter":
                for fragment in effect.get("fragments", []):
                    self._sprite_renderer.draw_particle(
                        x=fragment.get("x", 0) - cam_x,
                        y=fragment.get("y", 0),
                        size=fragment.get("size", 5),
                        color=fragment.get("color", "#ff0000"),
                        alpha=fragment.get("alpha", 1.0),
                        z_index=self.Z_EFFECTS + 1,
                    )
    
    def _render_screen_effects(self, state: dict) -> None:
        """Render screen-wide effects (glitch, vignette, cracks)."""
        effects = state.get("effects", {})
        glitch = effects.get("glitch", {})
        
        # Vignette (always on for horror atmosphere)
        self._sprite_renderer.draw_sprite(
            sprite_key=UI_PATHS.get("overlay_vignette", "overlay_vignette"),
            x=0, y=0,
            width=VIRTUAL_WIDTH,
            height=VIRTUAL_HEIGHT,
            alpha=0.3,
            z_index=self.Z_SCREEN_EFFECTS,
        )
        
        # Glitch scanlines
        if glitch.get("is_active", False):
            intensity = glitch.get("intensity", 0)
            self._sprite_renderer.draw_sprite(
                sprite_key="glitch_scanline",
                x=0, y=0,
                width=VIRTUAL_WIDTH,
                height=VIRTUAL_HEIGHT,
                alpha=intensity * 0.5,
                z_index=self.Z_SCREEN_EFFECTS + 1,
            )
        
        # Screen crack (stage 3 infection)
        if effects.get("screen_crack", False):
            self._sprite_renderer.draw_sprite(
                sprite_key=UI_PATHS.get("screen_crack", "screen_crack"),
                x=0, y=0,
                width=VIRTUAL_WIDTH,
                height=VIRTUAL_HEIGHT,
                alpha=0.7,
                z_index=self.Z_SCREEN_EFFECTS + 2,
            )
    
    def _render_parasite_overlay(self, state: dict) -> None:
        """Render parasite bug overlay."""
        parasite = state.get("effects", {}).get("parasite_overlay", {})
        
        if parasite.get("is_active", False):
            for bug in parasite.get("bugs", []):
                self._sprite_renderer.draw_sprite(
                    sprite_key="parasite_bug_overlay",
                    x=bug.get("x", 0),
                    y=bug.get("y", 0),
                    width=bug.get("size", 50),
                    height=bug.get("size", 50),
                    rotation=bug.get("rotation", 0),
                    alpha=bug.get("opacity", 1.0),
                    z_index=self.Z_PARASITE_OVERLAY,
                )
    
    def _render_hud(self, state: dict) -> None:
        """Render HUD elements."""
        hud = state.get("hud", {})
        
        # Health bar background
        self._sprite_renderer.draw_sprite(
            sprite_key=UI_PATHS.get("health_bar_bg", "health_bar_bg"),
            x=10, y=10,
            width=200, height=24,
            z_index=self.Z_HUD,
        )
        
        # Health bar fill
        if hud.get("health", 0) > 0:
            health_pct = hud.get("health_percentage", 1.0)
            self._sprite_renderer.draw_rectangle(
                x=14, y=14,
                width=int(192 * health_pct),
                height=16,
                color="#ff0000",
                alpha=1.0,
                z_index=self.Z_HUD + 1,
            )
        
        # Infection bar
        self._sprite_renderer.draw_sprite(
            sprite_key=UI_PATHS.get("infection_bar_bg", "infection_bar_bg"),
            x=10, y=38,
            width=200, height=20,
            z_index=self.Z_HUD,
        )
        
        infection_pct = hud.get("infection_percentage", 0.0) / 100
        if infection_pct > 0:
            self._sprite_renderer.draw_rectangle(
                x=14, y=42,
                width=int(192 * infection_pct),
                height=12,
                color="#8B00FF",
                alpha=1.0,
                z_index=self.Z_HUD + 1,
            )
        
        # Weapon display
        self._sprite_renderer.draw_sprite(
            sprite_key=UI_PATHS.get("weapon_frame", "weapon_frame"),
            x=VIRTUAL_WIDTH - 90, y=10,
            width=80, height=80,
            z_index=self.Z_HUD,
        )
        
        weapon = hud.get("current_weapon", "DEFAULT")
        self._sprite_renderer.draw_text(
            text=weapon[0] if weapon != "DEFAULT" else "-",
            x=VIRTUAL_WIDTH - 50, y=40,
            font_size=24,
            color="#ffffff",
            align="center",
            z_index=self.Z_HUD + 1,
        )
        
        # Bomb count
        bombs = hud.get("bombs", 0)
        if bombs > 0:
            self._sprite_renderer.draw_sprite(
                sprite_key=UI_PATHS.get("bomb_icon", "bomb_icon"),
                x=VIRTUAL_WIDTH - 90, y=95,
                width=24, height=24,
                z_index=self.Z_HUD,
            )
            self._sprite_renderer.draw_text(
                text=f"x{bombs}",
                x=VIRTUAL_WIDTH - 60, y=100,
                font_size=18,
                color="#ffffff",
                z_index=self.Z_HUD + 1,
            )
        
        # Boss health bar (if boss active)
        if hud.get("boss_active", False):
            boss_hp_pct = hud.get("boss_hp_percentage", 1.0)
            
            self._sprite_renderer.draw_sprite(
                sprite_key=UI_PATHS.get("boss_health_bar_bg", "boss_health_bar_bg"),
                x=VIRTUAL_WIDTH // 2 - 200, y=VIRTUAL_HEIGHT - 40,
                width=400, height=30,
                z_index=self.Z_HUD,
            )
            
            self._sprite_renderer.draw_rectangle(
                x=VIRTUAL_WIDTH // 2 - 196,
                y=VIRTUAL_HEIGHT - 36,
                width=int(392 * boss_hp_pct),
                height=22,
                color="#ff0000",
                alpha=1.0,
                z_index=self.Z_HUD + 1,
            )
            
            self._sprite_renderer.draw_text(
                text=hud.get("boss_name", ""),
                x=VIRTUAL_WIDTH // 2,
                y=VIRTUAL_HEIGHT - 45,
                font_size=14,
                color="#ffffff",
                align="center",
                z_index=self.Z_HUD + 1,
            )
        
        # Score
        self._sprite_renderer.draw_text(
            text=f"SCORE: {hud.get('score', 0)}",
            x=VIRTUAL_WIDTH - 10,
            y=VIRTUAL_HEIGHT - 20,
            font_size=12,
            color="#ffcc00",
            align="right",
            z_index=self.Z_HUD,
        )
        
        # Lives
        self._sprite_renderer.draw_text(
            text=f"LIVES: {hud.get('lives', 0)}",
            x=10,
            y=VIRTUAL_HEIGHT - 20,
            font_size=12,
            color="#ff4444",
            align="left",
            z_index=self.Z_HUD,
        )
    
    def _render_hand_guide(self, state: dict) -> None:
        """Render hand guide overlay (shows hand position)."""
        guide = state.get("hand_guide", {})
        if guide.get("visible", False):
            self._sprite_renderer.draw_sprite(
                sprite_key=UI_PATHS.get("hand_guide_overlay", "hand_guide_overlay"),
                x=VIRTUAL_WIDTH - 150,
                y=VIRTUAL_HEIGHT - 150,
                width=128,
                height=128,
                alpha=0.3,
                z_index=self.Z_HAND_GUIDE,
            )
    
    def _render_jumpscare(self, state: dict) -> None:
        """Render jump-scare overlay (topmost layer)."""
        jumpscare = state.get("effects", {}).get("jumpscare", {})
        if jumpscare.get("is_active", False):
            self._sprite_renderer.draw_sprite(
                sprite_key=jumpscare.get("image", ""),
                x=0, y=0,
                width=VIRTUAL_WIDTH,
                height=VIRTUAL_HEIGHT,
                alpha=jumpscare.get("opacity", 1.0),
                z_index=self.Z_JUMPSCARE,
            )
    
    def reset(self) -> None:
        """Reset the game renderer."""
        self._sprite_renderer.reset()
        self._background_layers.clear()
        self._current_background_key = ""
        logger.debug("GameRenderer reset")