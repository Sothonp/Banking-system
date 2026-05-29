"""
db_manager.py - Data Access Layer.
Responsibilities:
  - Manage the MySQL connection pool
  - Provide get/release helpers
  - Initialize DB schema (called ONCE from main.py only)
  - Provide raw SQL operations used by bank_service.py

This layer has NO business logic and NO user input/output.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from mysql.connector import pooling
import mysql.connector
from config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, POOL_NAME, POOL_SIZE


# Connection Pool

_db_pool: pooling.MySQLConnectionPool | None = None


def init_pool() -> None:
    # Create the connection pool. Call once at startup from main.py.
    global _db_pool
    try:
        _db_pool = pooling.MySQLConnectionPool(
            pool_name=POOL_NAME,
            pool_size=POOL_SIZE,
            pool_reset_session=True,
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
        )
        print("Database connection pool established successfully.")
    except mysql.connector.Error as e:
        print(f"Error creating connection pool: {e}")
        _db_pool = None
        raise


def get_connection() -> mysql.connector.MySQLConnection:
    #Borrow a connection from the pool. Always pair with release_connection().
    if _db_pool is None:
        raise RuntimeError("Connection pool is not initialized. Call init_pool() first.")
    return _db_pool.get_connection()


def release_connection(conn) -> None:
    # Return a connection back to the pool.
    if conn:
        conn.close()


# ── Schema Init

def init_db() -> None:
    # Create tables if they don't exist. Called ONCE from main.py.
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS accounts (
                id             INT AUTO_INCREMENT PRIMARY KEY,
                account_number VARCHAR(25)  UNIQUE NOT NULL,
                user_name      VARCHAR(100) NOT NULL,
                password       VARCHAR(255) NOT NULL,
                balance        DECIMAL(12,2) DEFAULT 0.00
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS TransactionHistory (
                transaction_id   INT PRIMARY KEY AUTO_INCREMENT,
                account_id       INT NOT NULL,
                transaction_type VARCHAR(20),
                amount           DECIMAL(10,2) NOT NULL,
                balance_after    DECIMAL(10,2) NOT NULL,
                timestamp        DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (account_id) REFERENCES accounts(id)
            )
        """)
        conn.commit()
        print("Database tables initialized successfully.")
    except mysql.connector.Error as e:
        if conn:
            conn.rollback()
        raise RuntimeError(f"Error initializing database: {e}") from e
    finally:
        release_connection(conn)


# ── Account Queries ───────────────────────────────────────────────────────────

def find_account_by_username(user_name: str) -> tuple | None:
    """Return raw DB row for account or None."""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, account_number, user_name, password, balance FROM accounts WHERE user_name = %s",
            (user_name,),
        )
        return cursor.fetchone()
    finally:
        release_connection(conn)


def find_account_by_account_number(account_number: str) -> tuple | None:
    # Return raw DB row for account or None.
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, account_number, user_name, password, balance FROM accounts WHERE account_number = %s",
            (account_number,),
        )
        return cursor.fetchone()
    finally:
        release_connection(conn)


def insert_account(user_name: str, account_number: str, password_hash: str, balance) -> None:
    """Insert a new account row."""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO accounts (user_name, account_number, password, balance) VALUES (%s, %s, %s, %s)",
            (user_name, account_number, password_hash, balance),
        )
        conn.commit()
    except mysql.connector.Error:
        if conn:
            conn.rollback()
        raise
    finally:
        release_connection(conn)


# ── Transaction Queries ───────────────────────────────────────────────────────

def get_transactions_for_account(account_id: int) -> list[tuple]:
    # Return all transactions for an account ordered by newest first.
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT transaction_id, account_id, transaction_type, amount, balance_after, timestamp
            FROM TransactionHistory
            WHERE account_id = %s
            ORDER BY timestamp DESC
        """, (account_id,))
        return cursor.fetchall()
    finally:
        release_connection(conn)