# """
# Game loop for CONTRA: HỒNG THỦY KÝ SINH.

# This module manages the main game loop running at target FPS,
# updating all game systems in the correct order.
# """

# import time
# from threading import Event, Thread
# from typing import List, Protocol, Optional

# from backend.config import TARGET_FPS
# from backend.utils.logger import get_logger

# logger = get_logger(__name__)


# class Updatable(Protocol):
#     """Protocol for objects that can be updated with delta time."""

#     def update(self, delta_time: float) -> None:
#         """Update the object with the given delta time."""
#         ...


# class GameLoop:
#     """Main game loop managing frame updates and system coordination."""

#     def __init__(self) -> None:
#         self._running = False
#         self._stop_event = Event()
#         self._thread: Optional[Thread] = None
#         self._systems: List[Updatable] = []

#         # FPS tracking
#         self._frame_count = 0
#         self._fps_timer = 0.0
#         self._last_time = time.time()

#         logger.info("GameLoop initialized with target FPS: %d", TARGET_FPS)

#     def add_system(self, system: Updatable) -> None:
#         """Add a system to be updated each frame."""
#         self._systems.append(system)
#         logger.debug("Added system: %s", type(system).__name__)

#     def start(self) -> None:
#         """Start the game loop in a separate thread."""
#         if self._running:
#             logger.warning("Game loop already running")
#             return

#         self._running = True
#         self._stop_event.clear()
#         self._thread = Thread(target=self._run_loop, daemon=True)
#         self._thread.start()
#         logger.info("Game loop started")

#     def stop(self) -> None:
#         """Stop the game loop."""
#         if not self._running:
#             return

#         self._running = False
#         self._stop_event.set()
#         if self._thread:
#             self._thread.join(timeout=1.0)
#         logger.info("Game loop stopped")

#     def _run_loop(self) -> None:
#         """Main loop execution."""
#         target_frame_time = 1.0 / TARGET_FPS
#         accumulator = 0.0

#         while self._running and not self._stop_event.is_set():
#             current_time = time.time()
#             delta_time = current_time - self._last_time
#             self._last_time = current_time

#             accumulator += delta_time

#             # Update FPS counter
#             self._fps_timer += delta_time
#             self._frame_count += 1

#             if self._fps_timer >= 5.0:
#                 fps = self._frame_count / self._fps_timer
#                 logger.info("FPS: %.1f", fps)
#                 self._frame_count = 0
#                 self._fps_timer = 0.0

#             # Fixed timestep updates
#             while accumulator >= target_frame_time:
#                 self._update(target_frame_time)
#                 accumulator -= target_frame_time

#             # Sleep to maintain target FPS
#             sleep_time = max(0.0, target_frame_time - accumulator)
#             if sleep_time > 0:
#                 time.sleep(sleep_time)

#     def _update(self, delta_time: float) -> None:
#         """Update all systems in the correct order."""
#         try:
#             # Update systems in priority order
#             for system in self._systems:
#                 system.update(delta_time)
#         except Exception as error:
#             logger.error("Error in game loop update: %s", error, exc_info=True)

#     def update(self, delta_time: float) -> None:
#         """Manual update for single-threaded testing."""
#         self._update(delta_time)
