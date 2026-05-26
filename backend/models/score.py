"""
Score model for CONTRA: HỒNG THỦY KÝ SINH.
Stores individual game session scores.
"""

import logging
from datetime import datetime
from backend.models.database import db

logger = logging.getLogger(__name__)


class Score(db.Model):
    """
    Score model for a single game session.

    Attributes:
        id: Unique identifier
        user_id: Foreign key to User
        score: Points achieved
        stage_reached: Highest stage reached (1-5)
        difficulty: Game difficulty
        infection_max: Highest infection level reached
        play_time: Total play time in seconds
        enemies_killed: Number of enemies defeated
        bosses_defeated: Number of bosses defeated (0-5)
        created_at: When the score was recorded
        user: Relationship to User model
    """
    __tablename__ = "scores"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    score = db.Column(db.Integer, nullable=False, default=0)
    stage_reached = db.Column(db.Integer, nullable=False, default=1)
    difficulty = db.Column(db.String(20), nullable=False, default="NORMAL")
    infection_max = db.Column(db.Float, default=0.0)
    play_time = db.Column(db.Float, default=0.0)
    enemies_killed = db.Column(db.Integer, default=0)
    bosses_defeated = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    user = db.relationship("User", back_populates="scores")

    def __repr__(self) -> str:
        return f"<Score {self.score} by User {self.user_id}>"

    def to_dict(self) -> dict:
        """Serialize score to dict."""
        return {
            "id": self.id,
            "player_name": self.user.username if self.user else "Unknown",
            "score": self.score,
            "stage_reached": self.stage_reached,
            "difficulty": self.difficulty,
            "infection_max": round(self.infection_max, 1),
            "play_time": round(self.play_time, 1),
            "enemies_killed": self.enemies_killed,
            "bosses_defeated": self.bosses_defeated,
            "date": self.created_at.isoformat() if self.created_at else None,
        }

    @classmethod
    def submit(
        cls,
        user_id: int,
        score: int,
        stage_reached: int,
        difficulty: str = "NORMAL",
        infection_max: float = 0.0,
        play_time: float = 0.0,
        enemies_killed: int = 0,
        bosses_defeated: int = 0,
    ) -> "Score":
        """
        Submit a new score.

        Args:
            user_id: User ID
            score: Points
            stage_reached: Stage reached
            difficulty: Difficulty level
            infection_max: Max infection
            play_time: Play time
            enemies_killed: Enemies killed
            bosses_defeated: Bosses defeated

        Returns:
            Created Score instance
        """
        score_entry = cls(
            user_id=user_id,
            score=score,
            stage_reached=stage_reached,
            difficulty=difficulty,
            infection_max=infection_max,
            play_time=play_time,
            enemies_killed=enemies_killed,
            bosses_defeated=bosses_defeated,
        )
        db.session.add(score_entry)
        db.session.commit()

        logger.info(
            f"Score submitted: user={user_id}, score={score}, stage={stage_reached}"
        )
        return score_entry

    @classmethod
    def get_leaderboard(
        cls,
        limit: int = 10,
        difficulty: str = None,
    ) -> list:
        """
        Get top scores leaderboard.

        Args:
            limit: Max entries
            difficulty: Filter by difficulty (optional)

        Returns:
            List of Score dicts
        """
        query = cls.query.order_by(cls.score.desc())

        if difficulty:
            query = query.filter_by(difficulty=difficulty.upper())

        scores = query.limit(limit).all()
        return [s.to_dict() for s in scores]

    @classmethod
    def get_player_best(cls, user_id: int) -> dict:
        """
        Get best stats for a player.

        Args:
            user_id: User ID

        Returns:
            Dict with best score, stage, etc.
        """
        best_score = cls.query.filter_by(user_id=user_id).order_by(cls.score.desc()).first()
        best_stage = cls.query.filter_by(user_id=user_id).order_by(cls.stage_reached.desc()).first()

        return {
            "best_score": best_score.score if best_score else 0,
            "best_stage": best_stage.stage_reached if best_stage else 0,
            "total_games": cls.query.filter_by(user_id=user_id).count(),
        }