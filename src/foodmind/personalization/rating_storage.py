
import sqlite3
from pathlib import Path
from datetime import datetime, timezone


# =====================================================
# DATABASE CONFIGURATION
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATABASE_FOLDER = PROJECT_ROOT / "data" / "processed"

DATABASE_PATH = DATABASE_FOLDER / "foodmind.db"


# =====================================================
# DATABASE CONNECTION
# =====================================================

def get_connection():
    """
    Create a connection to the FoodMind AI SQLite database.
    """
    DATABASE_FOLDER.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)

    return connection


# =====================================================
# INITIALIZE DATABASE
# =====================================================

def initialize_database():
    """
    Create the food ratings table if it does not exist.
    """
    with get_connection() as connection:

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS food_ratings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                food_name TEXT NOT NULL,
                rating INTEGER NOT NULL
                    CHECK (rating BETWEEN 1 AND 5),
                updated_at TEXT NOT NULL,

                UNIQUE(user_id, food_name)
            )
            """
        )


# =====================================================
# SAVE OR UPDATE A FOOD RATING
# =====================================================

def save_food_rating(food_name, rating, user_id="demo_user"):
    """
    Save a rating permanently.

    If the user has already rated the same food,
    the existing rating will be updated.
    """

    if not isinstance(food_name, str) or not food_name.strip():
        raise ValueError("Food name cannot be empty.")

    if isinstance(rating, bool) or not isinstance(rating, int):
        raise ValueError("Rating must be an integer from 1 to 5.")

    if not 1 <= rating <= 5:
        raise ValueError("Rating must be between 1 and 5.")

    if not isinstance(user_id, str) or not user_id.strip():
        raise ValueError("User ID cannot be empty.")

    initialize_database()

    updated_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:

        connection.execute(
            """
            INSERT INTO food_ratings (
                user_id,
                food_name,
                rating,
                updated_at
            )
            VALUES (?, ?, ?, ?)

            ON CONFLICT(user_id, food_name)
            DO UPDATE SET
                rating = excluded.rating,
                updated_at = excluded.updated_at
            """,
            (
                user_id.strip(),
                food_name.strip(),
                rating,
                updated_at
            )
        )

    return True


# =====================================================
# GET RATINGS FOR A USER
# =====================================================

def get_food_ratings(user_id="demo_user"):
    """
    Return all food ratings belonging to a user.
    """

    initialize_database()

    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT food_name, rating
            FROM food_ratings
            WHERE user_id = ?
            ORDER BY food_name
            """,
            (user_id,)
        ).fetchall()

    return {
        food_name: rating
        for food_name, rating in rows
    }


# =====================================================
# DELETE A FOOD RATING
# =====================================================

def delete_food_rating(food_name, user_id="demo_user"):
    """
    Delete one food rating belonging to a user.
    """

    with get_connection() as connection:

        connection.execute(
            """
            DELETE FROM food_ratings
            WHERE user_id = ?
            AND food_name = ?
            """,
            (user_id, food_name)
        )
