"""
models.py - Plain data classes (no DB logic, no business logic).
These are just structured containers for data passed between layers.
"""

from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime


@dataclass
class Account:
    id: int
    account_number: str
    user_name: str
    password_hash: str
    balance: Decimal

    @staticmethod
    def from_row(row: tuple) -> "Account":
        # Build an Account from a raw DB row tuple: (id, account_number, user_name, password, balance)."""
        return Account(
            id=row[0],
            account_number=row[1],
            user_name=row[2],
            password_hash=row[3],
            balance=Decimal(str(row[4])),
        )


@dataclass
class Transaction:
    transaction_id: int
    account_id: int
    transaction_type: str   # "Deposit", "Withdrawal", "Transfer"
    amount: Decimal
    balance_after: Decimal
    timestamp: datetime

    @staticmethod
    def from_row(row: tuple) -> "Transaction":
        """Build a Transaction from a DB row: (transaction_id, account_id, type, amount, balance_after, timestamp)."""
        return Transaction(
            transaction_id=row[0],
            account_id=row[1],
            transaction_type=row[2],
            amount=Decimal(str(row[3])),
            balance_after=Decimal(str(row[4])),
            timestamp=row[5],
        )