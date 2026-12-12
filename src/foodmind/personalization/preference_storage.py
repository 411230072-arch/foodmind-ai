
import sqlite3
import json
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
    """Connect to the existing FoodMind AI database."""

    DATABASE_FOLDER.mkdir(parents=True, exist_ok=True)

    return sqlite3.connect(DATABASE_PATH)


# =====================================================
# INITIALIZE PREFERENCES TABLE
# =====================================================

def initialize_preferences_table():
    """Create the user preferences table if necessary."""

    with get_connection() as connection:

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS user_preferences (

                user_id TEXT PRIMARY KEY,

                location TEXT NOT NULL,

                budget INTEGER NOT NULL,

                dietary_preferences TEXT NOT NULL,

                preferred_categories TEXT NOT NULL,

                nutrition_goal TEXT NOT NULL,

                updated_at TEXT NOT NULL
            )
            """
        )


# =====================================================
# SAVE USER PREFERENCES
# =====================================================

def save_user_preferences(
    location,
    budget,
    dietary_preferences,
    preferred_categories,
    nutrition_goal,
    user_id="demo_user"
):
    """Save or update a user's preferences permanently."""

    if not isinstance(user_id, str) or not user_id.strip():
        raise ValueError("User ID cannot be empty.")

    if not isinstance(location, str) or not location.strip():
        raise ValueError("Location cannot be empty.")

    if isinstance(budget, bool) or not isinstance(budget, int):
        raise ValueError("Budget must be an integer.")

    if budget <= 0:
        raise ValueError("Budget must be greater than zero.")

    if not isinstance(dietary_preferences, list):
        raise ValueError("Dietary preferences must be a list.")

    if not isinstance(preferred_categories, list):
        raise ValueError("Preferred categories must be a list.")

    if not isinstance(nutrition_goal, str) or not nutrition_goal.strip():
        raise ValueError("Nutrition goal cannot be empty.")

    initialize_preferences_table()

    updated_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:

        connection.execute(
            """
            INSERT INTO user_preferences (
                user_id,
                location,
                budget,
                dietary_preferences,
                preferred_categories,
                nutrition_goal,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(user_id)
            DO UPDATE SET

                location = excluded.location,

                budget = excluded.budget,

                dietary_preferences = excluded.dietary_preferences,

                preferred_categories = excluded.preferred_categories,

                nutrition_goal = excluded.nutrition_goal,

                updated_at = excluded.updated_at
            """,
            (
                user_id.strip(),
                location.strip(),
                budget,
                json.dumps(dietary_preferences),
                json.dumps(preferred_categories),
                nutrition_goal.strip(),
                updated_at
            )
        )

    return True


# =====================================================
# LOAD USER PREFERENCES
# =====================================================

def get_user_preferences(user_id="demo_user"):
    """Retrieve saved preferences for a user."""

    initialize_preferences_table()

    with get_connection() as connection:

        row = connection.execute(
            """
            SELECT
                location,
                budget,
                dietary_preferences,
                preferred_categories,
                nutrition_goal

            FROM user_preferences

            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()

    if row is None:

        return {
            "location": "Hualien City, Taiwan",
            "budget": 300,
            "dietary_preferences": [],
            "preferred_categories": [],
            "nutrition_goal": "No preference"
        }

    return {
        "location": row[0],
        "budget": row[1],
        "dietary_preferences": json.loads(row[2]),
        "preferred_categories": json.loads(row[3]),
        "nutrition_goal": row[4]
    }


# =====================================================
# DELETE USER PREFERENCES
# =====================================================

def delete_user_preferences(user_id="demo_user"):
    """Delete saved preferences for a user."""

    with get_connection() as connection:

        connection.execute(
            """
            DELETE FROM user_preferences
            WHERE user_id = ?
            """,
            (user_id,)
        )
