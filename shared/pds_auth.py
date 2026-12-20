import hashlib
import os
import secrets
from datetime import datetime, timezone

from database.db import get_db


ITERATIONS = 200_000


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${salt}${digest.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    try:
        algorithm, iterations, salt, expected = encoded.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), salt.encode(), int(iterations)
        )
        return secrets.compare_digest(digest.hex(), expected)
    except (TypeError, ValueError):
        return False


def ensure_test_users():
    users = (
        (
            os.getenv("PDS_ADMIN_USERNAME"),
            os.getenv("PDS_ADMIN_PASSWORD"),
            "Admin",
        ),
        (
            os.getenv("PDS_USER_USERNAME"),
            os.getenv("PDS_USER_PASSWORD"),
            "User / Analyst",
        ),
    )
    if not all(username and password for username, password, _ in users):
        return

    with get_db() as db:
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        for username, password, role in users:
            existing = db.execute(
                "SELECT id FROM users WHERE username = ?", (username,)
            ).fetchone()
            if existing is None:
                db.execute(
                    "INSERT INTO users (username, password_hash, role, active, created_at) "
                    "VALUES (?, ?, ?, 1, ?)",
                    (username, hash_password(password), role, now),
                )


def authenticate(username: str, password: str):
    with get_db() as db:
        user = db.execute(
            "SELECT username, password_hash, role, active FROM users WHERE username = ?",
            (username,),
        ).fetchone()
    if not user or not user["active"]:
        return None
    if not verify_password(password, user["password_hash"]):
        return None
    return {"username": user["username"], "role": user["role"]}


def audit(username: str, action: str, details: str = ""):
    with get_db() as db:
        db.execute(
            "INSERT INTO audit_log (username, action, details, timestamp) "
            "VALUES (?, ?, ?, ?)",
            (
                username,
                action,
                details,
                datetime.now(timezone.utc).isoformat(timespec="seconds"),
            ),
        )
