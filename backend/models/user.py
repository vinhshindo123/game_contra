"""
User model for CONTRA: HỒNG THỦY KÝ SINH.
Stores player profile information.
"""

import logging
from datetime import datetime
from backend.models.database import db

logger = logging.getLogger(__name__)


class User(db.Model):
    """
    User/Player model.

    Attributes:
        id: Unique identifier
        username: Player display name
        created_at: Account creation date
        last_played: Last game session date
        total_games: Number of games played
        highest_score: Personal best score
        highest_stage: Furthest stage reached
        scores: Relationship to Score model
    """
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_played = db.Column(db.DateTime, default=datetime.utcnow)
    total_games = db.Column(db.Integer, default=0)
    highest_score = db.Column(db.Integer, default=0)
    highest_stage = db.Column(db.Integer, default=0)

    # Relationships
    scores = db.relationship("Score", back_populates="user", lazy="dynamic", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<User {self.username}>"

    def to_dict(self) -> dict:
        """Serialize user to dict."""
        return {
            "id": self.id,
            "username": self.username,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_played": self.last_played.isoformat() if self.last_played else None,
            "total_games": self.total_games,
            "highest_score": self.highest_score,
            "highest_stage": self.highest_stage,
        }

    @classmethod
    def get_or_create(cls, username: str) -> "User":
        """
        Get existing user or create a new one.

        Args:
            username: Player name

        Returns:
            User instance
        """
        user = cls.query.filter_by(username=username).first()
        if user is None:
            user = cls(username=username)
            db.session.add(user)
            db.session.commit()
            logger.info(f"New user created: {username}")
        return user

    def update_stats(self, score: int, stage: int) -> None:
        """
        Update user stats after a game.

        Args:
            score: Score achieved
            stage: Stage reached
        """
        self.total_games += 1
        self.last_played = datetime.utcnow()

        if score > self.highest_score:
            self.highest_score = score
        if stage > self.highest_stage:
            self.highest_stage = stage

        db.session.commit()
        logger.debug(f"User {self.username} stats updated: score={score}, stage={stage}")