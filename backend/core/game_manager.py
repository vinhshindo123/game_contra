"""
Game Manager for CONTRA: HỒNG THỦY KÝ SINH.
Singleton that manages game states, score, lives, and stage transitions.
"""

from typing import Optional
import logging

from backend.config import (
    GameState, Difficulty, StageID, PLAYER_START_LIVES,
    DIFFICULTY_MULTIPLIERS, STAGE_NAMES,
)
from backend.core.event_system import EventSystem, GameEvent
from backend.core.state_machine import StateMachine

logger = logging.getLogger(__name__)


class GameManager:
    """
    Singleton game manager controlling the entire game flow.
    
    Responsibilities:
    - Manage game state (menu, playing, paused, game over)
    - Track score, lives, stage progression
    - Handle difficulty settings
    - Coordinate stage loading and transitions
    """
    
    _instance: Optional["GameManager"] = None
    
    def __new__(cls) -> "GameManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self) -> None:
        if self._initialized:
            return
        
        self._events = EventSystem()
        self._state_machine = StateMachine[GameState]("GameManager")
        
        # Game state variables
        self._current_game_state: GameState = GameState.BOOT
        self._current_stage: Optional[StageID] = None
        self._score: int = 0
        self._lives: int = PLAYER_START_LIVES
        self._difficulty: Difficulty = Difficulty.NORMAL
        self._is_boss_fight: bool = False
        self._stages_completed: set = set()
        self._checkpoint_stage: Optional[StageID] = None
        self._total_play_time: float = 0.0
        
        # Difficulty modifiers
        self._difficulty_mods: dict = DIFFICULTY_MULTIPLIERS[self._difficulty]
        
        # Setup game state machine
        self._setup_states()
        
        self._initialized = True
        logger.info("GameManager initialized")
    
    def _setup_states(self) -> None:
        """Configure the game state machine."""
        # Main states
        self._state_machine.add_state(GameState.MAIN_MENU, self._create_state("MAIN_MENU"))
        self._state_machine.add_state(GameState.STAGE_SELECT, self._create_state("STAGE_SELECT"))
        self._state_machine.add_state(GameState.SETTINGS, self._create_state("SETTINGS"))
        self._state_machine.add_state(GameState.PLAYING, self._create_state("PLAYING"))
        self._state_machine.add_state(GameState.PAUSED, self._create_state("PAUSED"))
        self._state_machine.add_state(GameState.BOSS_INTRO, self._create_state("BOSS_INTRO"))
        self._state_machine.add_state(GameState.GAME_OVER, self._create_state("GAME_OVER"))
        self._state_machine.add_state(GameState.CREDITS, self._create_state("CREDITS"))
        
        # Transitions
        self._state_machine.add_transition(GameState.MAIN_MENU, GameState.STAGE_SELECT)
        self._state_machine.add_transition(GameState.MAIN_MENU, GameState.SETTINGS)
        self._state_machine.add_transition(GameState.STAGE_SELECT, GameState.PLAYING)
        self._state_machine.add_transition(GameState.PLAYING, GameState.PAUSED)
        self._state_machine.add_transition(GameState.PAUSED, GameState.PLAYING)
        self._state_machine.add_transition(GameState.PLAYING, GameState.BOSS_INTRO)
        self._state_machine.add_transition(GameState.BOSS_INTRO, GameState.PLAYING)
        self._state_machine.add_transition(GameState.PLAYING, GameState.GAME_OVER)
        self._state_machine.add_transition(GameState.GAME_OVER, GameState.MAIN_MENU)
        self._state_machine.add_transition(GameState.GAME_OVER, GameState.PLAYING)
        
        self._state_machine.set_initial_state(GameState.MAIN_MENU)
    
    def _create_state(self, name: str):
        """Create a simple state for the game state machine."""
        from backend.core.state_machine import State
        
        class GameManagerState(State):
            def __init__(self, state_name):
                super().__init__(state_name)
            
            def enter(self, previous_state=None, **kwargs):
                logger.debug(f"Game state entered: {self.name}")
            
            def exit(self, next_state=None):
                logger.debug(f"Game state exited: {self.name}")
            
            def update(self, delta_time):
                pass
        
        return GameManagerState(name)
    
    # ==================== GAME FLOW METHODS ====================
    
    def start_new_game(self, difficulty: Difficulty = Difficulty.NORMAL) -> None:
        """
        Start a new game from the beginning.
        
        Args:
            difficulty: Selected difficulty level
        """
        self._score = 0
        self._difficulty = difficulty
        self._difficulty_mods = DIFFICULTY_MULTIPLIERS[difficulty]
        self._lives = self._difficulty_mods["lives"]
        self._stages_completed.clear()
        self._checkpoint_stage = None
        self._total_play_time = 0.0
        self._is_boss_fight = False
        
        logger.info(f"New game started: difficulty={difficulty.name}, lives={self._lives}")
        self._events.emit(GameEvent.GAME_STARTED, difficulty=difficulty.name)
        
        # Load first stage
        self.load_stage(StageID.CITY)
        self._state_machine.transition_to(GameState.PLAYING)
    
    def continue_game(self) -> bool:
        """
        Continue from last checkpoint.
        
        Returns:
            True if checkpoint exists and was loaded
        """
        if self._checkpoint_stage:
            self.load_stage(self._checkpoint_stage)
            self._state_machine.transition_to(GameState.PLAYING)
            logger.info(f"Game continued from stage: {self._checkpoint_stage}")
            return True
        logger.warning("No checkpoint to continue from")
        return False
    
    def load_stage(self, stage_id: StageID) -> None:
        """
        Load a specific stage.
        
        Args:
            stage_id: The stage to load
        """
        self._current_stage = stage_id
        self._checkpoint_stage = stage_id
        self._is_boss_fight = False
        
        logger.info(f"Stage loading: {stage_id} - {STAGE_NAMES.get(stage_id, 'Unknown')}")
        self._events.emit(
            GameEvent.STAGE_STARTED,
            stage_id=stage_id.value,
            stage_name=STAGE_NAMES.get(stage_id, "")
        )
    
    def complete_stage(self) -> None:
        """Mark current stage as completed and proceed."""
        if self._current_stage:
            self._stages_completed.add(self._current_stage)
            logger.info(f"Stage completed: {self._current_stage}")
            self._events.emit(
                GameEvent.STAGE_COMPLETED,
                stage_id=self._current_stage.value,
                stages_completed=len(self._stages_completed)
            )
            
            # Check if all stages completed
            if len(self._stages_completed) >= 5:
                self._events.emit(GameEvent.ALL_STAGES_COMPLETED)
                self._checkpoint_stage = None
            else:
                # Advance to next stage
                next_stage = StageID(self._current_stage.value + 1) if self._current_stage.value < 5 else None
                if next_stage:
                    self.load_stage(next_stage)
    
    def fail_stage(self) -> None:
        """Handle stage failure."""
        logger.info(f"Stage failed: {self._current_stage}")
        self._events.emit(
            GameEvent.STAGE_FAILED,
            stage_id=self._current_stage.value if self._current_stage else None
        )
    
    def player_died(self) -> None:
        """Handle player death."""
        self._lives -= 1
        logger.info(f"Player died. Lives remaining: {self._lives}")
        self._events.emit(GameEvent.PLAYER_DIED, lives_remaining=self._lives)
        
        if self._lives <= 0:
            self.game_over()
    
    def game_over(self) -> None:
        """Trigger game over."""
        logger.info(f"Game Over. Final score: {self._score}, stages: {len(self._stages_completed)}")
        self._state_machine.transition_to(GameState.GAME_OVER)
        self._events.emit(
            GameEvent.GAME_OVER,
            score=self._score,
            stages_completed=len(self._stages_completed)
        )
    
    def pause(self) -> None:
        """Pause the game."""
        if self._current_game_state == GameState.PLAYING:
            self._state_machine.transition_to(GameState.PAUSED)
            self._events.emit(GameEvent.GAME_PAUSED)
            logger.debug("Game paused")
    
    def resume(self) -> None:
        """Resume the game."""
        if self._current_game_state == GameState.PAUSED:
            self._state_machine.transition_to(GameState.PLAYING)
            self._events.emit(GameEvent.GAME_RESUMED)
            logger.debug("Game resumed")
    
    def restart(self) -> None:
        """Restart the game."""
        logger.info("Game restarting")
        self._events.emit(GameEvent.GAME_RESTARTED)
        self.start_new_game(self._difficulty)
    
    def start_boss_fight(self) -> None:
        """Signal that a boss fight is starting."""
        self._is_boss_fight = True
        self._state_machine.transition_to(GameState.BOSS_INTRO)
        self._events.emit(GameEvent.BOSS_ENCOUNTER_START)
        logger.info("Boss fight starting")
    
    def end_boss_fight(self) -> None:
        """Signal that the boss fight is over."""
        self._is_boss_fight = False
        self._state_machine.transition_to(GameState.PLAYING)
        logger.info("Boss fight ended")
    
    # ==================== SCORE METHODS ====================
    
    def add_score(self, points: int) -> None:
        """
        Add points to the score.
        
        Args:
            points: Amount to add
        """
        self._score += points
        logger.debug(f"Score: +{points} → {self._score}")
    
    def add_bonus_score(self, points: int, reason: str = "") -> None:
        """
        Add bonus score with reason logging.
        
        Args:
            points: Bonus points
            reason: Why bonus was awarded
        """
        self._score += points
        logger.info(f"Bonus score: +{points} ({reason}) → {self._score}")
    
    # ==================== UPDATE ====================
    
    def update(self, delta_time: float) -> None:
        """
        Update the game manager.
        
        Args:
            delta_time: Time since last frame
        """
        if self._current_game_state == GameState.PLAYING:
            self._total_play_time += delta_time
        self._state_machine.update(delta_time)
    
    # ==================== PROPERTIES ====================
    
    @property
    def score(self) -> int:
        return self._score
    
    @property
    def lives(self) -> int:
        return self._lives
    
    @property
    def difficulty(self) -> Difficulty:
        return self._difficulty
    
    @property
    def current_stage(self) -> Optional[StageID]:
        return self._current_stage
    
    @property
    def current_game_state(self) -> GameState:
        return self._state_machine.get_current_state() or GameState.BOOT
    
    @property
    def is_boss_fight(self) -> bool:
        return self._is_boss_fight
    
    @property
    def stages_completed_count(self) -> int:
        return len(self._stages_completed)
    
    @property
    def difficulty_multiplier(self, stat: str) -> float:
        return self._difficulty_mods.get(stat, 1.0)
    
    @property
    def total_play_time(self) -> float:
        return self._total_play_time
    
    def is_stage_completed(self, stage_id: StageID) -> bool:
        """Check if a specific stage has been completed."""
        return stage_id in self._stages_completed
    
    def is_stage_unlocked(self, stage_id: StageID) -> bool:
        """Check if a stage is unlocked (all previous stages completed)."""
        if stage_id == StageID.CITY:
            return True
        return StageID(stage_id.value - 1) in self._stages_completed
    
    def get_game_state_dict(self) -> dict:
        """Get full game state as a dictionary (for API/save)."""
        return {
            "state": self._current_game_state.name if self._current_game_state else "BOOT",
            "stage": self._current_stage.value if self._current_stage else None,
            "score": self._score,
            "lives": self._lives,
            "difficulty": self._difficulty.name,
            "is_boss_fight": self._is_boss_fight,
            "stages_completed": self.stages_completed_count,
            "play_time": self._total_play_time,
        }