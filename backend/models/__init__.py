"""
Models module for CONTRA: HỒNG THỦY KÝ SINH.
Database models for users and scores.
"""

from backend.models.database import db, init_db
from backend.models.user import User
from backend.models.score import Score

__all__ = ["db", "init_db", "User", "Score"]