import os
import sqlite3
import hashlib
import secrets

from pathlib import Path
from dotenv import load_dotenv
from fastapi import Header, HTTPException

load_dotenv()

DB_PATH = Path(__file__).parent / "api_keys.db"


def hash_key(api_key):
    return hashlib.sha256(api_key.encode()).hexdigest()


def init_api_key_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS api_keys (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                key_hash TEXT NOT NULL,
                request_count INTEGER DEFAULT 0
            )
        """)

        users = [
            ("user1", os.getenv("USER1_API_KEY")),
            ("user2", os.getenv("USER2_API_KEY"))
        ]

        for username, key in users:
            if key:
                conn.execute(
                    """INSERT INTO api_keys (username, key_hash)
                       VALUES (?, ?)
                       ON CONFLICT(username)
                       DO UPDATE SET key_hash = excluded.key_hash""",
                    (username, hash_key(key))
                )


async def verify_api_key(
    x_api_key: str | None = Header(default=None, alias="x-api-key")
):
    if not x_api_key:
        raise HTTPException(
            status_code=401,
            detail="API key missing"
        )

    init_api_key_db()
    provided_hash = hash_key(x_api_key)

    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT id, key_hash FROM api_keys"
        ).fetchall()

        for user_id, stored_hash in rows:
            if secrets.compare_digest(provided_hash, stored_hash):
                conn.execute(
                    """UPDATE api_keys
                       SET request_count = request_count + 1
                       WHERE id = ?""",
                    (user_id,)
                )
                return user_id

    raise HTTPException(
        status_code=403,
        detail="Invalid API key"
    )