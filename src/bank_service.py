"""
bank_service.py - Business Logic Layer.
Responsibilities:
  - Validate amounts and business rules (e.g. sufficient funds)
  - Call db_manager for SQL operations
  - Return success/failure with clear messages
  - Handle atomic transactions (deposit, withdraw, transfer)

This layer does NOT print menus or read input — that's main.py.
This layer does NOT write raw SQL — that's db_manager.py.
"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from decimal import Decimal
from models import Account, Transaction
import db_manager
import mysql.connector


# ── Balance ───

def get_balance(account: Account) -> Decimal:
    # Return the account's current balance fresh from DB.
    row = db_manager.find_account_by_username(account.user_name)
    if row is None:
        raise RuntimeError("Account not found.")
    return Decimal(str(row[4]))


# ── Deposit ───

def deposit(account: Account, amount: Decimal) -> Decimal:
    if amount <= 0:
        raise ValueError("Deposit amount must be greater than zero.")
    conn = None
    try:
        conn = db_manager.get_connection()
        conn.start_transaction()
        cursor = conn.cursor()

        cursor.execute("SELECT balance FROM accounts WHERE id = %s FOR UPDATE", (account.id,))
        row = cursor.fetchone()
        if row is None:
            raise RuntimeError("Account not found.")
        new_balance = Decimal(str(row[0])) + amount
        cursor.execute("UPDATE accounts SET balance = %s WHERE id = %s", (new_balance, account.id))
        cursor.execute(
            "INSERT INTO TransactionHistory (account_id, transaction_type, amount, balance_after) VALUES (%s, %s, %s, %s)",
            (account.id, "Deposit", amount, new_balance),
        )
        conn.commit()
        account.balance = new_balance
        return new_balance
    except mysql.connector.Error as e:
        if conn:
            conn.rollback()
        raise RuntimeError(f"Deposit failed: {e}") from e
    finally:
        db_manager.release_connection(conn)


def withdraw(account: Account, amount: Decimal) -> Decimal:
    if amount <= 0:
        raise ValueError("Withdrawal amount must be greater than zero.")

    conn = None
    try:
        conn = db_manager.get_connection()
        conn.start_transaction()
        cursor = conn.cursor()
        cursor.execute("SELECT balance FROM accounts WHERE id = %s FOR UPDATE", (account.id,))
        row = cursor.fetchone()
        if row is None:
            raise RuntimeError("Account not found.")
        current_balance = Decimal(str(row[0]))
        if amount > current_balance:
            raise ValueError(f"Insufficient funds. Available balance: ${current_balance:.2f}")
        new_balance = current_balance - amount
        cursor.execute("UPDATE accounts SET balance = %s WHERE id = %s", (new_balance, account.id))
        cursor.execute(
            "INSERT INTO TransactionHistory (account_id, transaction_type, amount, balance_after) VALUES (%s, %s, %s, %s)",
            (account.id, "Withdrawal", amount, new_balance),
        )
        conn.commit()
        account.balance = new_balance
        return new_balance

    except mysql.connector.Error as e:
        if conn:
            conn.rollback()
        raise RuntimeError(f"Withdrawal failed: {e}") from e
    finally:
        db_manager.release_connection(conn)

def transfer(sender: Account, recipient_username: str, amount: Decimal) -> Decimal:
    if amount <= 0:
        raise ValueError("Transfer amount must be greater than zero.")
    if recipient_username == sender.user_name:
        raise ValueError("You cannot transfer to yourself.")
    recipient_row = db_manager.find_account_by_username(recipient_username)
    if recipient_row is None:
        raise ValueError(f"Recipient '{recipient_username}' not found.")
    recipient = Account.from_row(recipient_row)
    conn = None
    try:
        conn = db_manager.get_connection()
        conn.start_transaction()
        cursor = conn.cursor()

        # Lock both rows in consistent order (smallest id first) to prevent deadlocks
        ids = sorted([sender.id, recipient.id])
        cursor.execute("SELECT id, balance FROM accounts WHERE id IN (%s, %s) FOR UPDATE", ids)
        rows = {row[0]: Decimal(str(row[1])) for row in cursor.fetchall()}
        sender_balance = rows[sender.id]
        if amount > sender_balance:
            raise ValueError(f"Insufficient funds. Available balance: ${sender_balance:.2f}")
        sender_new_balance = sender_balance - amount
        recipient_new_balance = rows[recipient.id] + amount
        cursor.execute("UPDATE accounts SET balance = %s WHERE id = %s", (sender_new_balance, sender.id))
        cursor.execute("UPDATE accounts SET balance = %s WHERE id = %s", (recipient_new_balance, recipient.id))
        cursor.execute(
            "INSERT INTO TransactionHistory (account_id, transaction_type, amount, balance_after) VALUES (%s, %s, %s, %s)",
            (sender.id,"Transfer Out", amount, sender_new_balance),
        )
        cursor.execute(
            "INSERT INTO TransactionHistory (account_id, transaction_type, amount, balance_after) VALUES (%s, %s, %s, %s)",
            (recipient.id, "Transfer In",  amount, recipient_new_balance),
        )
        conn.commit()
        sender.balance = sender_new_balance
        return sender_new_balance

    except mysql.connector.Error as e:
        if conn:
            conn.rollback()
        raise RuntimeError(f"Transfer failed and was rolled back: {e}") from e
    finally:
        db_manager.release_connection(conn)



def get_transaction_history(account: Account) -> list[Transaction]:
    rows = db_manager.get_transactions_for_account(account.id)
    return [Transaction.from_row(row) for row in rows]