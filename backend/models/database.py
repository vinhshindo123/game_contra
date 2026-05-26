"""
Database setup for CONTRA: HỒNG THỦY KÝ SINH.
SQLAlchemy configuration and initialization.
"""

import logging
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

logger = logging.getLogger(__name__)

# SQLAlchemy instance
db = SQLAlchemy()


def init_db(app: Flask) -> None:
    """
    Initialize the database with the Flask app.

    Args:
        app: Flask application instance
    """
    # Database URL from environment or default SQLite
    db_url = os.environ.get(
        "DATABASE_URL",
        "sqlite:///contra_parasite_deluge.db"
    )

    app.config["SQLALCHEMY_DATABASE_URI"] = db_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    # Create tables
    with app.app_context():
        db.create_all()

    logger.info(f"Database initialized: {db_url}")