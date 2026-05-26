"""
Player Parasite System for CONTRA: HỒNG THỦY KÝ SINH.
Manages infection levels, stage transitions, and infection effects on gameplay.
"""

import random
from typing import Optional
import logging

from backend.config import (
    INFECTION_MAX,
    INFECTION_STAGE_1_THRESHOLD,
    INFECTION_STAGE_2_THRESHOLD,
    INFECTION_STAGE_3_THRESHOLD,
    INFECTION_PER_ENEMY_TOUCH,
    INFECTION_PER_LASER_SHOT,
    INFECTION_PER_BOMB_SHOT,
    INFECTION_CURE_AMOUNT,
    INFECTION_CALM_REDUCTION,
    INFECTION_BUG_FAIL_PENALTY,
    InfectionStage,
    WeaponType,
)
from backend.core.event_system import EventSystem, GameEvent
from backend.player.player import Player

logger = logging.getLogger(__name__)


class PlayerParasite:
    """
    Manages the parasite infection system for a player.
    
    Handles:
    - Infection level tracking
    - Stage transitions (CLEAN → STAGE_1 → STAGE_2 → STAGE_3 → TRANSFORMED)
    - Automatic infection increases (fog, weapon use, enemy touch)
    - Infection reduction (cure item, calm gesture)
    - Random effects per stage:
        Stage 1: Screen distortion, whispers
        Stage 2: Hallucinations, wall bleeding, hand trembling
        Stage 3: Loss of control, random actions
        TRANSFORMED: Game over
    """
    
    def __init__(self, player: Player) -> None:
        """
        Initialize the parasite system.
        
        Args:
            player: The Player to manage infection for
        """
        self.player = player
        self._events = EventSystem()
        
        # Timers for random effects
        self._whisper_timer: float = 0.0
        self._whisper_interval: float = 5.0
        self._hallucination_timer: float = 0.0
        self._hallucination_interval: float = 15.0
        self._random_action_timer: float = 0.0
        self._random_action_interval: float = 3.0
        
        # Glitch timer
        self._glitch_timer: float = 0.0
        self._glitch_interval: float = 10.0
        
        logger.info("PlayerParasite initialized")
    
    # ==================== INFECTION CHANGES ====================
    
    def increase(
        self, 
        amount: float, 
        reason: str = "unknown",
        source_position: Optional[tuple] = None
    ) -> None:
        """
        Increase infection level.
        
        Args:
            amount: How much to increase
            reason: Why infection increased
            source_position: Where the infection source was
        """
        old_stage = self.player.infection_stage
        self.player.add_infection(amount, reason)
        
        # If stage changed, trigger appropriate effects
        new_stage = self.player.infection_stage
        if new_stage != old_stage:
            self._on_stage_changed(old_stage, new_stage)
    
    def decrease(self, amount: float, reason: str = "cure") -> None:
        """
        Decrease infection level.
        
        Args:
            amount: How much to reduce
            reason: Why infection decreased
        """
        self.player.reduce_infection(amount)
        logger.info(f"Infection decreased by {amount} ({reason})")
    
    def increase_from_enemy_touch(self) -> None:
        """Increase infection from enemy contact."""
        self.increase(INFECTION_PER_ENEMY_TOUCH, "enemy_touch")
    
    def increase_from_weapon(self, weapon_type: WeaponType) -> None:
        """
        Increase infection from weapon use.
        
        Args:
            weapon_type: The weapon being fired
        """
        if weapon_type == WeaponType.LASER:
            self.increase(INFECTION_PER_LASER_SHOT, "laser_use")
        elif weapon_type == WeaponType.BOMB_LAUNCHER:
            self.increase(INFECTION_PER_BOMB_SHOT, "bomb_use")
    
    def increase_from_fog(self, delta_time: float) -> None:
        """
        Gradual infection increase from standing in Miasma fog.
        
        Args:
            delta_time: Time spent in fog
        """
        from backend.config import INFECTION_PER_SECOND_IN_FOG
        amount = INFECTION_PER_SECOND_IN_FOG * delta_time
        self.increase(amount, "miasma_fog")
    
    def cure(self) -> None:
        """Use cure item to reduce infection by 40%."""
        self.decrease(INFECTION_CURE_AMOUNT, "cure_item")
        logger.info("Cure item used!")
    
    def calm(self) -> None:
        """Perform calm gesture to reduce infection by 5%."""
        self.decrease(INFECTION_CALM_REDUCTION, "calm_gesture")
        logger.debug("Calm gesture performed")
    
    def bug_fail_penalty(self) -> None:
        """Penalty for failing to shake off parasite bug."""
        self.increase(INFECTION_BUG_FAIL_PENALTY, "bug_timeout")
    
    # ==================== STAGE EFFECTS ====================
    
    def _on_stage_changed(self, old_stage: InfectionStage, new_stage: InfectionStage) -> None:
        """
        Handle stage transition effects.
        
        Args:
            old_stage: Previous infection stage
            new_stage: New infection stage
        """
        logger.warning(f"Infection stage: {old_stage.name} → {new_stage.name}")
        
        if new_stage == InfectionStage.STAGE_1:
            logger.info("Stage 1: Screen distortion and whispers begin")
            self._events.emit(GameEvent.GLITCH_TRIGGERED, intensity=0.3)
        
        elif new_stage == InfectionStage.STAGE_2:
            logger.warning("Stage 2: Hallucinations and wall bleeding")
            self._events.emit(GameEvent.HALLUCINATION_STARTED)
            self._events.emit(GameEvent.GLITCH_TRIGGERED, intensity=0.6)
        
        elif new_stage == InfectionStage.STAGE_3:
            logger.critical("Stage 3: Loss of control imminent!")
            self._events.emit(GameEvent.INFECTION_CRITICAL)
            self._events.emit(GameEvent.GLITCH_TRIGGERED, intensity=0.9)
        
        elif new_stage == InfectionStage.TRANSFORMED:
            logger.critical("TRANSFORMED: Player became a Red Talon monster")
            # Handled by Player._transform()
    
    # ==================== UPDATE ====================
    
    def update(self, delta_time: float) -> None:
        """
        Update parasite effects each frame.
        
        Args:
            delta_time: Time since last frame
        """
        if not self.player.is_alive():
            return
        
        stage = self.player.infection_stage
        
        # Stage 1+: Random whispers
        if stage.value >= InfectionStage.STAGE_1.value:
            self._whisper_timer -= delta_time
            if self._whisper_timer <= 0:
                self._trigger_whisper()
                self._whisper_timer = random.uniform(5.0, 10.0)
        
        # Stage 2+: Hallucinations
        if stage.value >= InfectionStage.STAGE_2.value:
            self._hallucination_timer -= delta_time
            if self._hallucination_timer <= 0:
                self._trigger_hallucination()
                self._hallucination_timer = random.uniform(12.0, 20.0)
        
        # Stage 3: Random loss of control
        if stage == InfectionStage.STAGE_3:
            self._random_action_timer -= delta_time
            if self._random_action_timer <= 0:
                self._trigger_random_action()
                self._random_action_timer = random.uniform(2.0, 5.0)
        
        # Random glitch effects (all stages > CLEAN)
        if stage != InfectionStage.CLEAN:
            self._glitch_timer -= delta_time
            if self._glitch_timer <= 0:
                intensity = stage.value * 0.3
                self._events.emit(GameEvent.GLITCH_TRIGGERED, intensity=intensity)
                self._glitch_timer = random.uniform(5.0, 15.0)
    
    def _trigger_whisper(self) -> None:
        """Trigger a random whisper audio event."""
        whisper_index = random.randint(1, 3)
        logger.debug(f"Whisper triggered: type={whisper_index}")
        self._events.emit(
            GameEvent.SFX_PLAYED,
            sfx_name=f"whisper_0{whisper_index}",
            volume=0.4
        )
    
    def _trigger_hallucination(self) -> None:
        """Spawn a hallucination (fake enemy or effect)."""
        if random.random() < 0.3:  # 30% chance per interval
            logger.debug("Hallucination spawned")
            self._events.emit(GameEvent.HALLUCINATION_SPAWNED)
    
    def _trigger_random_action(self) -> None:
        """Trigger a random involuntary action in stage 3."""
        actions = ['shoot', 'move', 'jump', 'twitch']
        action = random.choice(actions)
        logger.debug(f"Involuntary action: {action}")
    
    # ==================== UTILITY ====================
    
    def get_stage_description(self) -> str:
        """Get a human-readable description of current infection stage."""
        descriptions = {
            InfectionStage.CLEAN: "Sạch - Chưa nhiễm khuẩn",
            InfectionStage.STAGE_1: "Giai đoạn 1 - Biến dạng nhẹ, ảo thanh",
            InfectionStage.STAGE_2: "Giai đoạn 2 - Ảo giác, tường rỉ máu",
            InfectionStage.STAGE_3: "Giai đoạn 3 - Mất kiểm soát!",
            InfectionStage.TRANSFORMED: "ĐÃ BIẾN ĐỔI - TRỞ THÀNH RED TALON",
        }
        return descriptions.get(self.player.infection_stage, "Không xác định")
    
    def get_infection_percentage(self) -> float:
        """Get infection as percentage (0-100)."""
        return self.player.infection
    
    def get_stage(self) -> InfectionStage:
        """Get current infection stage."""
        return self.player.infection_stage
    
    def is_clean(self) -> bool:
        """Check if player is infection-free."""
        return self.player.infection_stage == InfectionStage.CLEAN
    
    def is_transformed(self) -> bool:
        """Check if player has transformed."""
        return self.player.infection_stage == InfectionStage.TRANSFORMED
    
    def reset(self) -> None:
        """Reset the parasite system (on player death, new game)."""
        self._whisper_timer = 5.0
        self._hallucination_timer = 15.0
        self._random_action_timer = 3.0
        self._glitch_timer = 10.0
        logger.debug("PlayerParasite reset")
    
    def to_dict(self) -> dict:
        """Serialize parasite state."""
        return {
            "infection": self.player.infection,
            "stage": self.player.infection_stage.name,
            "stage_description": self.get_stage_description(),
            "is_clean": self.is_clean(),
            "is_transformed": self.is_transformed(),
        }