"""
Event System for CONTRA: HỒNG THỦY KÝ SINH.
Uses Observer pattern for decoupled communication between game modules.

All game events are defined here. Modules subscribe to events they care about
and emit events when something happens.
"""

from enum import Enum, auto
from typing import Any, Callable, Dict, List, Optional, Union
import logging

logger = logging.getLogger(__name__)


class GameEvent(Enum):
    """All game events that modules can subscribe to."""
    
    # ==================== PLAYER EVENTS ====================
    PLAYER_SPAWNED = auto()
    PLAYER_DIED = auto()
    PLAYER_RESPAWNED = auto()
    PLAYER_HIT = auto()
    PLAYER_JUMPED = auto()
    PLAYER_MOVED = auto()
    PLAYER_LANDED = auto()
    PLAYER_FIRED = auto()
    PLAYER_TRANSFORMED = auto()  # Turned into monster (100% infection)
    
    # ==================== WEAPON EVENTS ====================
    WEAPON_FIRED = auto()
    WEAPON_SWITCHED = auto()
    WEAPON_PICKED_UP = auto()
    WEAPON_AMMO_LOW = auto()
    BOMB_ACTIVATED = auto()
    
    # ==================== ITEM EVENTS ====================
    ITEM_SPAWNED = auto()
    ITEM_PICKED_UP = auto()
    ITEM_EXPIRED = auto()
    ITEM_CURE_USED = auto()
    
    # ==================== ENEMY EVENTS ====================
    ENEMY_SPAWNED = auto()
    ENEMY_DAMAGED = auto()
    ENEMY_KILLED = auto()
    ENEMY_ATTACKED = auto()
    ALL_ENEMIES_CLEARED = auto()
    
    # ==================== BOSS EVENTS ====================
    BOSS_ENCOUNTER_START = auto()
    BOSS_ENTERED = auto()
    BOSS_PHASE_CHANGED = auto()
    BOSS_DAMAGED = auto()
    BOSS_DEFEATED = auto()
    BOSS_WEAK_POINT_EXPOSED = auto()
    
    # ==================== INFECTION EVENTS ====================
    INFECTION_CHANGED = auto()
    INFECTION_STAGE_CHANGED = auto()
    INFECTION_CRITICAL = auto()           # >90%
    INFECTION_STABILIZED = auto()          # Used Cure item
    CALM_GESTURE_PERFORMED = auto()
    PARASITE_BUG_APPEARED = auto()
    PARASITE_BUG_SHAKEN_OFF = auto()
    PARASITE_BUG_FAILED = auto()
    
    # ==================== STAGE EVENTS ====================
    STAGE_LOADING = auto()
    STAGE_STARTED = auto()
    STAGE_COMPLETED = auto()
    STAGE_FAILED = auto()
    STAGE_RESTARTED = auto()
    CHECKPOINT_REACHED = auto()
    ALL_STAGES_COMPLETED = auto()
    
    # ==================== HORROR EVENTS ====================
    JUMPSCARE_TRIGGERED = auto()
    JUMPSCARE_ENDED = auto()
    HALLUCINATION_STARTED = auto()
    HALLUCINATION_ENDED = auto()
    HALLUCINATION_SPAWNED = auto()
    HALLUCINATION_DESTROYED = auto()
    GLITCH_TRIGGERED = auto()
    GLITCH_ENDED = auto()
    
    # ==================== GESTURE EVENTS ====================
    GESTURE_DETECTED = auto()
    GESTURE_LOST = auto()
    GESTURE_CALIBRATED = auto()
    GESTURE_LEFT_HAND = auto()
    GESTURE_RIGHT_HAND = auto()
    GESTURE_DUAL_HAND = auto()
    
    # ==================== GAME STATE EVENTS ====================
    GAME_STARTED = auto()
    GAME_PAUSED = auto()
    GAME_RESUMED = auto()
    GAME_OVER = auto()
    GAME_RESTARTED = auto()
    GAME_QUIT = auto()
    DIFFICULTY_CHANGED = auto()
    
    # ==================== AUDIO EVENTS ====================
    MUSIC_CHANGED = auto()
    MUSIC_STOPPED = auto()
    SFX_PLAYED = auto()
    AMBIENT_CHANGED = auto()
    
    # ==================== UI EVENTS ====================
    REQUEST_ENEMY_SPAWN = auto()
    HUD_UPDATED = auto()
    SCREEN_SHAKE = auto()
    SCREEN_FLASH = auto()
    MENU_NAVIGATED = auto()
    MENU_SELECTED = auto()


class EventSystem:
    """
    Singleton event bus for game-wide communication.
    
    Usage:
        events = EventSystem()
        events.subscribe(GameEvent.PLAYER_DIED, self.on_player_died)
        events.emit(GameEvent.PLAYER_DIED, killer="boss", position=(100, 200))
    """
    
    _instance: Optional["EventSystem"] = None
    
    def __new__(cls) -> "EventSystem":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self) -> None:
        if self._initialized:
            return
        self._listeners: Dict[Union[GameEvent, str], List[Callable[..., None]]] = {}
        self._one_shot_listeners: Dict[Union[GameEvent, str], List[Callable[..., None]]] = {}
        self._event_history: List[tuple] = []
        self._max_history: int = 100
        self._initialized = True
        logger.info("EventSystem initialized")
    
    def _normalize_event(self, event: Union[GameEvent, str]) -> Union[GameEvent, str]:
        return event if isinstance(event, GameEvent) else str(event)
    
    def subscribe(self, event: Union[GameEvent, str], callback: Callable[..., None]) -> None:
        """
        Subscribe to a game event. Callback will be called every time event emits.
        
        Args:
            event: The GameEvent to listen for
            callback: Function to call when event occurs (receives **kwargs)
        """
        event = self._normalize_event(event)
        if event not in self._listeners:
            self._listeners[event] = []
        if callback not in self._listeners[event]:
            self._listeners[event].append(callback)
            event_name = event.name if isinstance(event, GameEvent) else str(event)
            logger.debug(f"Subscribed: {callback.__name__} → {event_name}")
    
    def subscribe_once(self, event: Union[GameEvent, str], callback: Callable[..., None]) -> None:
        """
        Subscribe to an event but only trigger once, then auto-unsubscribe.
        
        Args:
            event: The GameEvent to listen for once
            callback: Function to call (once) when event occurs
        """
        event = self._normalize_event(event)
        if event not in self._one_shot_listeners:
            self._one_shot_listeners[event] = []
        self._one_shot_listeners[event].append(callback)
        event_name = event.name if isinstance(event, GameEvent) else str(event)
        logger.debug(f"Subscribed (once): {callback.__name__} → {event_name}")
    
    def unsubscribe(self, event: Union[GameEvent, str], callback: Callable[..., None]) -> None:
        """
        Unsubscribe from a game event.
        
        Args:
            event: The GameEvent to stop listening
            callback: The function to remove
        """
        event = self._normalize_event(event)
        if event in self._listeners and callback in self._listeners[event]:
            self._listeners[event].remove(callback)
            event_name = event.name if isinstance(event, GameEvent) else str(event)
            logger.debug(f"Unsubscribed: {callback.__name__} from {event_name}")
        if event in self._one_shot_listeners and callback in self._one_shot_listeners[event]:
            self._one_shot_listeners[event].remove(callback)
    
    def emit(self, event: Union[GameEvent, str], **kwargs: Any) -> None:
        """
        Emit a game event, notifying all subscribers.
        
        Args:
            event: The GameEvent to emit
            **kwargs: Additional data to pass to callbacks (must be serializable)
        """
        # Normalize event key and add event metadata
        event = self._normalize_event(event)
        import time
        kwargs['_timestamp'] = time.time()
        kwargs['_event_name'] = event.name if isinstance(event, GameEvent) else str(event)
        
        # Store in history
        self._event_history.append((event, kwargs))
        if len(self._event_history) > self._max_history:
            self._event_history.pop(0)
        
        event_name = event.name if isinstance(event, GameEvent) else str(event)
        logger.debug(f"Event: {event_name} | data={kwargs}")
        
        # Notify regular subscribers
        if event in self._listeners:
            for callback in self._listeners[event]:
                try:
                    callback(**kwargs)
                except Exception as e:
                    event_name = event.name if isinstance(event, GameEvent) else str(event)
                    logger.error(
                        f"Callback error: {callback.__name__} for {event_name}: {e}",
                        exc_info=True
                    )
        
        # Notify one-shot subscribers and remove them
        if event in self._one_shot_listeners:
            one_shots = self._one_shot_listeners[event].copy()
            self._one_shot_listeners[event].clear()
            for callback in one_shots:
                try:
                    callback(**kwargs)
                except Exception as e:
                    logger.error(
                        f"One-shot callback error: {callback.__name__}: {e}",
                        exc_info=True
                    )
    
    def get_listener_count(self, event: Optional[Union[GameEvent, str]] = None) -> int:
        """
        Get the number of listeners for debugging.
        
        Args:
            event: Specific event or None for total across all events
            
        Returns:
            Number of listeners
        """
        if event:
            event = self._normalize_event(event)
            return len(self._listeners.get(event, []))
        return sum(len(listeners) for listeners in self._listeners.values())
    
    def get_recent_events(self, count: int = 10) -> List[tuple]:
        """
        Get recent event history for debugging.
        
        Args:
            count: Number of recent events to return
            
        Returns:
            List of (GameEvent, kwargs) tuples
        """
        return self._event_history[-count:]
    
    def clear(self) -> None:
        """Clear all listeners and history (useful for testing/reset)."""
        self._listeners.clear()
        self._one_shot_listeners.clear()
        self._event_history.clear()
        logger.info("EventSystem cleared")
    
    def clear_event(self, event: Union[GameEvent, str]) -> None:
        """Clear all listeners for a specific event."""
        event = self._normalize_event(event)
        if event in self._listeners:
            del self._listeners[event]
        if event in self._one_shot_listeners:
            del self._one_shot_listeners[event]
        event_name = event.name if isinstance(event, GameEvent) else str(event)
        logger.debug(f"Cleared listeners for {event_name}")