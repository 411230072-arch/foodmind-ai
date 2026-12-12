
import hashlib
import hmac
import secrets
import sqlite3
import uuid

from pathlib import Path


# =====================================================
# DATABASE CONFIGURATION
# =====================================================

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATABASE_PATH = (
    PROJECT_ROOT / "data" / "processed" / "foodmind.db"
)

PASSWORD_ITERATIONS = 600_000


# =====================================================
# DATABASE CONNECTION
# =====================================================

def get_connection():
    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection


# =====================================================
# INITIALIZE USERS TABLE
# =====================================================

def initialize_auth_table():

    with get_connection() as connection:

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                username TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                password_salt TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        connection.commit()


# =====================================================
# PASSWORD HASHING
# =====================================================

def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_bytes(32)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_ITERATIONS
    )

    return password_hash, salt


# =====================================================
# REGISTER NEW USER
# =====================================================

def register_user(username, password):

    username = username.strip().lower()

    if not username:
        raise ValueError("Please enter a username.")

    if len(username) < 3:
        raise ValueError(
            "Username must contain at least 3 characters."
        )

    if len(username) > 30:
        raise ValueError(
            "Username cannot exceed 30 characters."
        )

    if not all(
        character.isalnum() or character in "_-"
        for character in username
    ):
        raise ValueError(
            "Username can only contain letters, numbers, "
            "underscores, and hyphens."
        )

    if len(password) < 8:
        raise ValueError(
            "Password must contain at least 8 characters."
        )

    initialize_auth_table()

    password_hash, password_salt = hash_password(password)

    user_id = str(uuid.uuid4())

    try:

        with get_connection() as connection:

            connection.execute(
                """
                INSERT INTO users (
                    user_id,
                    username,
                    password_hash,
                    password_salt
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    user_id,
                    username,
                    password_hash.hex(),
                    password_salt.hex()
                )
            )

            connection.commit()

        return {
            "user_id": user_id,
            "username": username
        }

    except sqlite3.IntegrityError:

        raise ValueError(
            "This username is already registered. "
            "Please choose another one."
        )


# =====================================================
# AUTHENTICATE USER
# =====================================================

def authenticate_user(username, password):

    username = username.strip().lower()

    initialize_auth_table()

    with get_connection() as connection:

        user = connection.execute(
            """
            SELECT
                user_id,
                username,
                password_hash,
                password_salt
            FROM users
            WHERE username = ?
            """,
            (username,)
        ).fetchone()

    if user is None:
        return None

    stored_hash = bytes.fromhex(
        user["password_hash"]
    )

    stored_salt = bytes.fromhex(
        user["password_salt"]
    )

    entered_hash, _ = hash_password(
        password,
        stored_salt
    )

    if not hmac.compare_digest(
        stored_hash,
        entered_hash
    ):
        return None

    return {
        "user_id": user["user_id"],
        "username": user["username"]
    }
