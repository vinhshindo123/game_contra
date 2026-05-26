"""
Generic State Machine for CONTRA: HỒNG THỦY KÝ SINH.
Used by Player, Enemies, Bosses, and Game states.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Generic, List, Optional, Set, Tuple, TypeVar
import logging

logger = logging.getLogger(__name__)

# Type variable for state identifiers (usually Enum or str)
T = TypeVar('T')


class State(ABC):
    """
    Abstract base class for a state in the state machine.
    
    Each state has enter/exit/update lifecycle methods.
    """
    
    def __init__(self, name: str) -> None:
        self.name = name
        self.state_machine: Optional["StateMachine"] = None
    
    @abstractmethod
    def enter(self, previous_state: Optional[str] = None, **kwargs: Any) -> None:
        """
        Called when entering this state.
        
        Args:
            previous_state: Name of the state we're coming from
            **kwargs: Additional data passed during transition
        """
        pass
    
    @abstractmethod
    def exit(self, next_state: Optional[str] = None) -> None:
        """
        Called when exiting this state.
        
        Args:
            next_state: Name of the state we're transitioning to
        """
        pass
    
    @abstractmethod
    def update(self, delta_time: float) -> None:
        """
        Called every frame while this state is active.
        
        Args:
            delta_time: Time elapsed since last frame in seconds
        """
        pass
    
    def can_transition_to(self, target_state: str) -> bool:
        """
        Override to restrict which states this state can transition to.
        
        Args:
            target_state: Name of the state to check
            
        Returns:
            True if transition is allowed (default: allow all)
        """
        return True
    
    def can_transition_from(self, source_state: str) -> bool:
        """
        Override to restrict which states can transition to this state.
        
        Args:
            source_state: Name of the state trying to enter
            
        Returns:
            True if transition is allowed (default: allow all)
        """
        return True
    
    def __repr__(self) -> str:
        return f"State({self.name})"


class StateMachine(Generic[T]):
    """
    Generic state machine that manages states and transitions.
    
    Type parameter T is the type used for state identifiers (typically Enum or str).
    
    Usage:
        sm = StateMachine()
        sm.add_state("idle", IdleState())
        sm.add_state("run", RunState())
        sm.add_transition("idle", "run", lambda: is_moving)
        sm.set_initial_state("idle")
        sm.update(dt)
    """
    
    def __init__(self, owner_name: str = "Unknown") -> None:
        self._states: Dict[T, State] = {}
        self._transitions: Dict[T, List[Tuple[T, callable]]] = {}
        self._current_state: Optional[State] = None
        self._current_state_id: Optional[T] = None
        self._previous_state_id: Optional[T] = None
        self._owner_name = owner_name
        self._is_active: bool = False
        self._locked: bool = False
        logger.debug(f"StateMachine created for: {owner_name}")
    
    def add_state(self, state_id: T, state: State) -> None:
        """
        Add a state to the machine.
        
        Args:
            state_id: Unique identifier for the state (e.g., Enum value)
            state: State instance
        """
        state.state_machine = self
        self._states[state_id] = state
        logger.debug(f"[{self._owner_name}] Added state: {state_id}")
    
    def add_transition(
        self, 
        from_state: T, 
        to_state: T, 
        condition: callable = None
    ) -> None:
        """
        Add a possible transition between states.
        
        Args:
            from_state: Source state ID
            to_state: Target state ID
            condition: Optional function that returns True if transition allowed.
                      If None, transition is always allowed.
        """
        if from_state not in self._transitions:
            self._transitions[from_state] = []
        self._transitions[from_state].append((to_state, condition or (lambda: True)))
        logger.debug(f"[{self._owner_name}] Transition: {from_state} → {to_state}")
    
    def add_transitions_from(
        self, 
        from_state: T, 
        to_states: List[T],
        condition: callable = None
    ) -> None:
        """
        Add multiple outgoing transitions from a state.
        
        Args:
            from_state: Source state ID
            to_states: List of target state IDs
            condition: Optional condition function
        """
        for to_state in to_states:
            self.add_transition(from_state, to_state, condition)
    
    def set_initial_state(self, state_id: T) -> None:
        """
        Set the initial state without calling enter.
        
        Args:
            state_id: The state to start in
        """
        if state_id not in self._states:
            raise ValueError(f"State '{state_id}' not found in state machine")
        
        self._current_state = self._states[state_id]
        self._current_state_id = state_id
        self._is_active = True
        logger.info(f"[{self._owner_name}] Initial state: {state_id}")
        self._current_state.enter(previous_state=None)
    
    def transition_to(
        self, 
        target_state: T, 
        force: bool = False,
        **kwargs: Any
    ) -> bool:
        """
        Attempt to transition to a new state.
        
        Args:
            target_state: The state to transition to
            force: If True, bypass all conditions and restrictions
            **kwargs: Data to pass to enter() and exit() methods
            
        Returns:
            True if transition was successful
        """
        if self._locked and not force:
            logger.warning(f"[{self._owner_name}] Transition blocked (locked): → {target_state}")
            return False
        
        if target_state not in self._states:
            logger.error(f"[{self._owner_name}] Unknown target state: {target_state}")
            return False
        
        if self._current_state_id == target_state:
            logger.debug(f"[{self._owner_name}] Already in state: {target_state}")
            return False
        
        # Check if transition is valid
        if not force:
            if not self._can_transition(self._current_state_id, target_state):
                logger.debug(
                    f"[{self._owner_name}] Transition not allowed: "
                    f"{self._current_state_id} → {target_state}"
                )
                return False
        
        # Perform transition
        previous_id = self._current_state_id
        previous_state = self._current_state
        
        # Lock during transition to prevent re-entry
        self._locked = True
        
        try:
            # Exit current state
            if previous_state and previous_id != target_state:
                previous_state.exit(next_state=str(target_state))
            
            # Enter new state
            new_state = self._states[target_state]
            new_state.enter(previous_state=str(previous_id), **kwargs)
            
            # Update references
            self._previous_state_id = previous_id
            self._current_state = new_state
            self._current_state_id = target_state
            
            logger.info(
                f"[{self._owner_name}] Transition: {previous_id} → {target_state}"
            )
            return True
            
        except Exception as e:
            logger.error(
                f"[{self._owner_name}] Transition failed: {previous_id} → {target_state}: {e}",
                exc_info=True
            )
            return False
            
        finally:
            self._locked = False
    
    def update(self, delta_time: float) -> None:
        """
        Update the current state.
        
        Args:
            delta_time: Time since last frame in seconds
        """
        if self._current_state and self._is_active:
            try:
                self._current_state.update(delta_time)
            except Exception as e:
                logger.error(
                    f"[{self._owner_name}] Update error in state "
                    f"'{self._current_state_id}': {e}",
                    exc_info=True
                )
    
    def force_transition(self, target_state: T, **kwargs: Any) -> bool:
        """
        Force a transition, bypassing all conditions.
        
        Args:
            target_state: State to force transition to
            **kwargs: Data to pass to states
            
        Returns:
            True if successful
        """
        return self.transition_to(target_state, force=True, **kwargs)
    
    def get_current_state(self) -> Optional[T]:
        """Get the current state ID."""
        return self._current_state_id
    
    def get_previous_state(self) -> Optional[T]:
        """Get the previous state ID."""
        return self._previous_state_id
    
    def is_in_state(self, state_id: T) -> bool:
        """Check if currently in a specific state."""
        return self._current_state_id == state_id
    
    def get_available_transitions(self) -> List[T]:
        """
        Get all valid transitions from current state.
        
        Returns:
            List of state IDs that can be transitioned to
        """
        if self._current_state_id is None:
            return []
        
        available = []
        if self._current_state_id in self._transitions:
            for target_id, condition in self._transitions[self._current_state_id]:
                try:
                    if condition() and self._can_transition(self._current_state_id, target_id):
                        available.append(target_id)
                except Exception as e:
                    logger.warning(
                        f"[{self._owner_name}] Condition check failed: "
                        f"{self._current_state_id} → {target_id}: {e}"
                    )
        return available
    
    def get_all_states(self) -> List[T]:
        """Get all registered state IDs."""
        return list(self._states.keys())
    
    def is_active(self) -> bool:
        """Check if the state machine is active."""
        return self._is_active
    
    def pause(self) -> None:
        """Pause the state machine (stops updates)."""
        self._is_active = False
        logger.debug(f"[{self._owner_name}] StateMachine paused")
    
    def resume(self) -> None:
        """Resume the state machine."""
        self._is_active = True
        logger.debug(f"[{self._owner_name}] StateMachine resumed")
    
    def reset(self) -> None:
        """Reset the state machine to inactive."""
        if self._current_state:
            try:
                self._current_state.exit(next_state=None)
            except Exception:
                pass
        self._current_state = None
        self._current_state_id = None
        self._previous_state_id = None
        self._is_active = False
        self._locked = False
        logger.debug(f"[{self._owner_name}] StateMachine reset")
    
    def _can_transition(self, from_id: Optional[T], to_id: T) -> bool:
        """Internal check if a transition is valid."""
        if from_id is None:
            return True  # Initial state setup
        
        from_state = self._states.get(from_id)
        to_state = self._states.get(to_id)
        
        if from_state and not from_state.can_transition_to(str(to_id)):
            return False
        if to_state and not to_state.can_transition_from(str(from_id)):
            return False
        
        # Check defined transitions
        if from_id in self._transitions:
            for target_id, condition in self._transitions[from_id]:
                if target_id == to_id:
                    try:
                        return condition()
                    except Exception:
                        return False
        
        # If no transitions defined, allow all (or return False)
        return True  # Permissive by default
    
    def __repr__(self) -> str:
        return (
            f"StateMachine(owner={self._owner_name}, "
            f"current={self._current_state_id}, "
            f"states={len(self._states)})"
        )