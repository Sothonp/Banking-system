"""
auth.py - Authentication Layer.
Responsibilities:
  - Collect registration / login input from user
  - Hash passwords (with salt via PBKDF2)
  - Verify credentials against DB
  - Return Account model objects (not raw tuples)

This layer does NOT update balances or do transfers — that's bank_service.py.
"""

import sys
import os
import hashlib

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from models import Account
from db_manager import find_account_by_username, insert_account, find_account_by_account_number
import mysql.connector


# ── Password Helpers ───────────────────────────────────────────────────────────

def _hash_password(password: str, salt: str | None = None) -> str:
    """
    Hash a password using PBKDF2-HMAC-SHA256 with a random salt.
    Stored format: <hex_salt>:<hex_hash>
    Two users with the same password produce different hashes (rainbow-table safe).
    """
    if salt is None:
        salt = os.urandom(16).hex()
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 260_000)
    return f"{salt}:{dk.hex()}"


def _verify_password(plain: str, stored: str) -> bool:
    """Re-hash with the stored salt and compare. Falls back to legacy SHA-256 hashes."""
    try:
        salt, _ = stored.split(":", 1)
        return _hash_password(plain, salt) == stored
    except ValueError:
        return hashlib.sha256(plain.encode()).hexdigest() == stored


# ── Public Functions ───────────────────────────────────────────────────────────

def register() -> Account | None:
    """Collect input, validate, hash password, save to DB. Returns Account or None."""
    print("\n--- Register ---")
    try:
        user_name      = input("Enter username: ").strip()
        password       = input("Enter password: ").strip()
        account_number = input("Enter account number: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nRegistration cancelled.")
        return None

    if not user_name or not password or not account_number:
        print("All fields are required.")
        return None

    if find_account_by_username(user_name) is not None:
        print("Username already exists. Please choose another.")
        return None

    if find_account_by_account_number(account_number) is not None:
        print("Account number already exists. Please choose another.")
        return None

    try:
        insert_account(user_name, account_number, _hash_password(password), 0.00)
    except mysql.connector.IntegrityError:
        print("Registration failed: duplicate account number or username.")
        return None
    except Exception as e:
        print(f"Registration failed: {e}")
        return None

    print("Registration successful!")
    row = find_account_by_username(user_name)
    return Account.from_row(row) if row else None


def login() -> Account | None:
    """Verify credentials against DB. Returns Account on success or None on failure."""
    print("\n--- Login ---")
    try:
        user_name = input("Enter username: ").strip()
        password  = input("Enter password: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nLogin cancelled.")
        return None

    if not user_name or not password:
        print("Username and password cannot be empty.")
        return None

    row = find_account_by_username(user_name)
    if row is None or not _verify_password(password, Account.from_row(row).password_hash):
        print("Invalid username or password.")
        return None

    print("Login successful. Access granted.")
    return Account.from_row(row)