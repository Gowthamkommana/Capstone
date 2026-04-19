"""
core/auth.py

Simple file-based user authentication.
Passwords are hashed with SHA-256 (not plaintext as in the original).
"""

from __future__ import annotations

import getpass
import hashlib
import json
import os
from pathlib import Path

from config import USERS_DIR

_USER_DB_PATH = os.path.join(USERS_DIR, "user_info.json")


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def _load_db() -> dict[str, str]:
    if not os.path.exists(_USER_DB_PATH):
        return {}
    with open(_USER_DB_PATH, "r") as f:
        return json.load(f)


def _save_db(db: dict[str, str]) -> None:
    os.makedirs(USERS_DIR, exist_ok=True)
    with open(_USER_DB_PATH, "w") as f:
        json.dump(db, f, indent=2)


def register() -> str | None:
    """
    Register a new user interactively.

    Returns:
        The username on success, or None on failure.
    """
    db = _load_db()
    username = input("👤 Choose a username: ").strip()
    if not username:
        print("❌ Username cannot be empty.")
        return None
    if username in db:
        print(f"⚠️ Username '{username}' already exists. Please log in instead.")
        return None

    password = getpass.getpass("🔐 Create a password: ").strip()
    if not password:
        print("❌ Password cannot be empty.")
        return None

    db[username] = _hash_password(password)
    _save_db(db)

    # Create user directories
    user_base = Path(USERS_DIR) / username
    (user_base / "resume").mkdir(parents=True, exist_ok=True)
    (user_base / "logs").mkdir(parents=True, exist_ok=True)

    print(f"✅ Account created for '{username}'. Please log in to continue.")
    return None  # Force them to log in


def login() -> str | None:
    """
    Log in an existing user interactively.

    Returns:
        The username on success, or None on failure.
    """
    db = _load_db()
    username = input("👤 Enter your username: ").strip()
    if username not in db:
        print(f"❌ Username '{username}' not found. Please register first.")
        return None

    password = getpass.getpass("🔐 Enter your password: ").strip()
    if db[username] != _hash_password(password):
        print("❌ Incorrect password.")
        return None

    print(f"✅ Welcome back, {username}!")
    return username


def authenticate() -> str | None:
    """
    Prompt the user to log in or register.

    Returns:
        Authenticated username, or None on failure / after registration.
    """
    print("\n🎙️  Welcome to VOCAHIRE Interview Coach\n")
    choice = input("Do you want to (1) Login  or  (2) Register? ").strip()

    if choice == "1":
        return login()
    elif choice == "2":
        return register()
    else:
        print("❌ Invalid choice.")
        return None
