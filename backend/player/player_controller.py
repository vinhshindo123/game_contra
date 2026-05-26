"""
Player Controller for CONTRA: HỒNG THỦY KÝ SINH.
Maps gesture input to player actions. Updated for dual-hand control.
"""

from typing import Optional
import logging

from backend.config import (
    PlayerState,
    InfectionStage,
    GESTURE_DEADZONE_CENTER,
    GESTURE_DEADZONE_FULL,
)
from backend.core.event_system import EventSystem, GameEvent
from backend.player.player import Player
from backend.gesture.gesture_detector import GestureResult, GestureType

logger = logging.getLogger(__name__)


class PlayerController:
    """
    Translates gesture detection results into player actions.
    
    Dual-hand mapping:
    - LEFT HAND: Movement (open hand position → move direction)
    - RIGHT HAND: Aiming & Shooting (gun pose → aim direction, trigger pull → fire)
    - COMBINED:
        - Both fists up → Jump
        - Both hands crossed (X) → Bomb
        - Both hands open + steady → Calm
        - Left/Right shake → Shake off bugs
        - Fist + pull down → Tear illusion
    
    Also handles infection effects that alter player control:
    - Stage 2: Hand trembling (random offset to aim)
    - Stage 3: Random involuntary actions (shooting, movement)
    """
    
    def __init__(self, player: Player) -> None:
        """
        Initialize the player controller.
        
        Args:
            player: The Player instance to control
        """
        self.player = player
        self._events = EventSystem()
        
        # Input state
        self.move_direction: float = 0.0
        self.aim_angle: float = 0.0  # Degrees: 0=right, 90=up, -90=down
        self.aim_direction_x: float = 1.0
        self.aim_direction_y: float = 0.0
        self.is_jumping: bool = False
        self.is_shooting: bool = False
        self.wants_switch_weapon: bool = False
        self.wants_bomb: bool = False
        self.wants_shake_off: bool = False
        self.wants_calm: bool = False
        self.wants_tear: bool = False
        
        # Input smoothing
        self._smoothed_move: float = 0.0
        self._smoothing = 0.7
        
        # Jump buffer
        self._jump_pressed: bool = False
        self._jump_buffer_timer: float = 0.0
        self._jump_buffer_max: float = 0.15  # seconds
        
        # Switch weapon debounce
        self._switch_cooldown: float = 0.0
        self._switch_cooldown_time: float = 0.3
        
        # Bomb debounce
        self._bomb_cooldown: float = 0.0
        self._bomb_cooldown_time: float = 2.0
        
        # Infection random control
        self._infection_action_timer: float = 0.0
        self._infection_action_interval: float = 3.0
        
        logger.info("PlayerController initialized")
    
    # ==================== PROCESS GESTURE INPUT ====================
    
    def process_dual_hand(
        self,
        left_gesture: Optional[GestureResult],
        right_gesture: Optional[GestureResult],
        delta_time: float
    ) -> None:
        """
        Process dual-hand gesture input and update player actions.
        
        Args:
            left_gesture: Left hand gesture result (movement)
            right_gesture: Right hand gesture result (aim/shoot)
            delta_time: Time since last frame
        """
        # Reset action flags
        self.is_jumping = False
        self.is_shooting = False
        self.wants_switch_weapon = False
        self.wants_bomb = False
        self.wants_shake_off = False
        self.wants_calm = False
        self.wants_tear = False
        
        # Process left hand (movement)
        if left_gesture:
            self._process_left_hand(left_gesture)
        
        # Process right hand (aim and shoot)
        if right_gesture:
            self._process_right_hand(right_gesture)
        
        # Process combined gestures
        if left_gesture and right_gesture:
            self._process_combined_gestures(left_gesture, right_gesture, delta_time)
        
        # Apply infection effects
        self._apply_infection_effects(delta_time)
        
        # Apply debounce timers
        self._update_cooldowns(delta_time)
    
    def _process_left_hand(self, gesture: GestureResult) -> None:
        """
        Process left hand for movement.
        
        Args:
            gesture: Left hand gesture result
        """
        # Movement from open hand
        if gesture.gesture in [GestureType.OPEN_HAND, GestureType.GUN_POSE]:
            hand_x = gesture.hand_position[0]  # 0-1 normalized
            
            # Deadzone calculation
            if abs(hand_x - 0.5) < GESTURE_DEADZONE_CENTER:
                self.move_direction = 0.0
            elif abs(hand_x - 0.5) > GESTURE_DEADZONE_FULL:
                self.move_direction = 1.0 if hand_x > 0.5 else -1.0
            else:
                # Proportional movement in the active zone
                active_range = GESTURE_DEADZONE_FULL - GESTURE_DEADZONE_CENTER
                offset = abs(hand_x - 0.5) - GESTURE_DEADZONE_CENTER
                speed = offset / active_range
                self.move_direction = speed if hand_x > 0.5 else -speed
        else:
            self.move_direction = 0.0
        
        # Shake detection
        if gesture.gesture == GestureType.SHAKE:
            self.wants_shake_off = True
            self.move_direction = 0.0
        
        # Tear detection
        if gesture.gesture == GestureType.TEAR:
            self.wants_tear = True
            self.move_direction = 0.0
    
    def _process_right_hand(self, gesture: GestureResult) -> None:
        """
        Process right hand for aiming and shooting.
        
        Args:
            gesture: Right hand gesture result
        """
        # Aiming from gun pose
        if gesture.gesture in [GestureType.GUN_POSE, GestureType.TRIGGER_PULL]:
            self.aim_angle = gesture.gun_angle
            
            # Convert angle to direction vector
            import math
            angle_rad = math.radians(self.aim_angle)
            self.aim_direction_x = math.cos(angle_rad)
            self.aim_direction_y = -math.sin(angle_rad)  # Negative because Y is inverted
            
            # Clamp to 8 directions
            self.aim_direction_x = self._snap_to_8_directions(self.aim_direction_x)
            self.aim_direction_y = self._snap_to_8_directions(self.aim_direction_y)
        
        # Shooting from trigger pull
        if gesture.gesture == GestureType.TRIGGER_PULL:
            self.is_shooting = True
        
        # Weapon switch from pinch
        if gesture.gesture == GestureType.PINCH:
            self.wants_switch_weapon = True
        
        # Shake also on right hand
        if gesture.gesture == GestureType.SHAKE:
            self.wants_shake_off = True
    
    def _process_combined_gestures(
        self,
        left: GestureResult,
        right: GestureResult,
        delta_time: float
    ) -> None:
        """
        Process gestures that require both hands.
        
        Args:
            left: Left hand gesture
            right: Right hand gesture
            delta_time: Time since last frame
        """
        # Jump: both fists up
        if left.gesture == GestureType.FIST_UP and right.gesture == GestureType.FIST_UP:
            self.is_jumping = True
            self.move_direction = 0.0  # Stop movement during jump
        
        # Bomb: both hands crossed
        if left.gesture == GestureType.X_POSE and right.gesture == GestureType.X_POSE:
            self.wants_bomb = True
            self.move_direction = 0.0
        
        # Calm: both hands open + steady (detected by gesture system)
        if left.gesture == GestureType.CALM_POSE and right.gesture == GestureType.CALM_POSE:
            self.wants_calm = True
            self.move_direction = 0.0
    
    def _apply_infection_effects(self, delta_time: float) -> None:
        """
        Apply infection-based control disruptions.
        
        Args:
            delta_time: Time since last frame
        """
        if self.player.state in [PlayerState.DEAD, PlayerState.TRANSFORMED]:
            return
        
        import random
        
        # Stage 2: Hand trembling (slight random offset to aim)
        if self.player.infection_stage == InfectionStage.STAGE_2:
            self.aim_direction_x += random.uniform(-0.1, 0.1)
            self.aim_direction_y += random.uniform(-0.1, 0.1)
        
        # Stage 3: Random involuntary actions
        if self.player.infection_stage == InfectionStage.STAGE_3:
            self._infection_action_timer -= delta_time
            if self._infection_action_timer <= 0:
                self._infection_action_timer = random.uniform(
                    2.0, self._infection_action_interval
                )
                action = random.choice(['shoot', 'move', 'jump'])
                
                if action == 'shoot':
                    self.is_shooting = True
                    logger.debug("Infection: involuntary shooting")
                elif action == 'move':
                    self.move_direction = random.choice([-0.5, 0.5])
                    logger.debug("Infection: involuntary movement")
                elif action == 'jump':
                    self.is_jumping = True
                    logger.debug("Infection: involuntary jump")
    
    def _update_cooldowns(self, delta_time: float) -> None:
        """Update all debounce cooldown timers."""
        if self._switch_cooldown > 0:
            self._switch_cooldown -= delta_time
            if self._switch_cooldown <= 0:
                self.wants_switch_weapon = False
        
        if self._bomb_cooldown > 0:
            self._bomb_cooldown -= delta_time
            if self._bomb_cooldown <= 0:
                self.wants_bomb = False
    
    # ==================== APPLY ACTIONS TO PLAYER ====================
    
    def apply_actions(self, delta_time: float) -> None:
        """
        Apply processed actions to the player.
        Called after process_dual_hand.
        
        Args:
            delta_time: Time since last frame
        """
        if self.player.state in [PlayerState.DEAD, PlayerState.TRANSFORMED]:
            return
        
        # Movement
        self.player.move(self.move_direction)
        
        # Jump
        if self.is_jumping:
            self.player.jump()
        
        # Shooting is handled by the weapon system (reads is_shooting)
        
        # Weapon switch
        if self.wants_switch_weapon and self._switch_cooldown <= 0:
            self.player.switch_weapon()
            self._switch_cooldown = self._switch_cooldown_time
        
        # Bomb
        if self.wants_bomb and self._bomb_cooldown <= 0:
            if self.player.activate_bomb():
                self._bomb_cooldown = self._bomb_cooldown_time
        
        # Shake off parasite bugs
        if self.wants_shake_off:
            self.player.shake_off_bug()
        
        # Calm (reduce infection)
        if self.wants_calm:
            self.player.reduce_infection(5.0)
            self._events.emit(GameEvent.CALM_GESTURE_PERFORMED)
        
        # Tear illusion
        if self.wants_tear:
            self._events.emit(GameEvent.HALLUCINATION_DESTROYED)
    
    # ==================== SINGLE HAND LEGACY SUPPORT ====================
    
    def process_gesture(self, gesture: GestureResult, delta_time: float) -> None:
        """
        Legacy single-hand processing (wraps to dual-hand).
        
        Args:
            gesture: Single gesture result
            delta_time: Time since last frame
        """
        # Treat single hand as right hand for aiming/shooting
        self.process_dual_hand(
            left_gesture=gesture if gesture.gesture == GestureType.OPEN_HAND else None,
            right_gesture=gesture,
            delta_time=delta_time
        )
    
    # ==================== UTILITY ====================
    
    def _snap_to_8_directions(self, value: float) -> float:
        """Snap a float direction to nearest 8-direction increment."""
        # 8 directions: -1, -0.707, 0, 0.707, 1
        directions = [-1.0, -0.707, 0.0, 0.707, 1.0]
        closest = min(directions, key=lambda d: abs(d - value))
        # Don't snap very small values to 0.707, keep at 0
        if abs(value) < 0.3 and abs(closest) > 0.5:
            return 0.0
        return closest
    
    def reset(self) -> None:
        """Reset controller state (on player death, stage change, etc.)."""
        self.move_direction = 0.0
        self.aim_angle = 0.0
        self.aim_direction_x = 1.0
        self.aim_direction_y = 0.0
        self.is_jumping = False
        self.is_shooting = False
        self.wants_switch_weapon = False
        self.wants_bomb = False
        self.wants_shake_off = False
        self.wants_calm = False
        self.wants_tear = False
        self._smoothed_move = 0.0
        self._switch_cooldown = 0.0
        self._bomb_cooldown = 0.0
        logger.debug("PlayerController reset")
    
    def to_dict(self) -> dict:
        """Serialize controller state for debugging."""
        return {
            "move_direction": round(self.move_direction, 2),
            "aim_angle": round(self.aim_angle, 1),
            "aim_x": round(self.aim_direction_x, 2),
            "aim_y": round(self.aim_direction_y, 2),
            "is_jumping": self.is_jumping,
            "is_shooting": self.is_shooting,
            "wants_bomb": self.wants_bomb,
            "wants_shake_off": self.wants_shake_off,
        }