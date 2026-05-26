"""
Logging Configuration for CONTRA: HỒNG THỦY KÝ SINH.
Sets up logging with file and console outputs.
"""

import logging
import os
import sys
from datetime import datetime
from typing import Optional


def setup_logging(
    app=None,
    log_level: int = logging.DEBUG,
    log_file: str = "backend/utils/game.log",
    console_level: int = logging.INFO,
) -> None:
    """
    Configure logging for the entire application.

    Args:
        app: Flask app instance (optional - sets app.logger)
        log_level: File logging level
        log_file: Path to log file
        console_level: Console logging level
    """
    # Create root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    # Clear existing handlers
    root_logger.handlers.clear()

    # Formatter
    formatter = logging.Formatter(
        fmt="[%(asctime)s] [%(levelname)-8s] [%(name)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # File handler
    try:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(log_level)
        file_handler.setFormatter(formatter)
        root_logger.addHandler(file_handler)
    except Exception as e:
        print(f"Warning: Could not create log file: {e}", file=sys.stderr)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(console_level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    # Configure Flask logger if app provided
    if app:
        app.logger.handlers = root_logger.handlers
        app.logger.setLevel(log_level)

    # Quiet down some noisy libraries
    logging.getLogger("werkzeug").setLevel(logging.WARNING)
    logging.getLogger("engineio").setLevel(logging.WARNING)
    logging.getLogger("socketio").setLevel(logging.WARNING)

    root_logger.info("=" * 60)
    root_logger.info(f"Logging initialized at {datetime.now().isoformat()}")
    root_logger.info(f"Log file: {log_file}")
    root_logger.info("=" * 60)


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger with the given name.

    Args:
        name: Logger name (usually __name__)

    Returns:
        Configured logger instance
    """
    return logging.getLogger(name)


class GameLogger:
    """
    Game-specific logger with additional context.
    """

    def __init__(self, module_name: str):
        self._logger = logging.getLogger(module_name)

    def debug(self, msg: str, **kwargs) -> None:
        self._logger.debug(self._format(msg, **kwargs))

    def info(self, msg: str, **kwargs) -> None:
        self._logger.info(self._format(msg, **kwargs))

    def warning(self, msg: str, **kwargs) -> None:
        self._logger.warning(self._format(msg, **kwargs))

    def error(self, msg: str, **kwargs) -> None:
        self._logger.error(self._format(msg, **kwargs))

    def critical(self, msg: str, **kwargs) -> None:
        self._logger.critical(self._format(msg, **kwargs))

    def _format(self, msg: str, **kwargs) -> str:
        if kwargs:
            extra = " | ".join(f"{k}={v}" for k, v in kwargs.items())
            return f"{msg} [{extra}]"
        return msg