

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from decimal import Decimal, InvalidOperation
from models import Account
import auth
import bank_service
import db_manager




def _read_int(prompt: str) -> int | None:
    """Read an integer from the user. Returns None on invalid input."""
    try:
        return int(input(prompt).strip())
    except (ValueError, EOFError):
        print("Invalid input. Please enter a number.")
        return None


def _read_decimal(prompt: str) -> Decimal | None:
    """Read a decimal amount from the user. Returns None on invalid input."""
    try:
        return Decimal(input(prompt).strip())
    except (InvalidOperation, EOFError):
        print("Invalid amount. Please enter a valid number.")
        return None


def _banking_menu(account: Account) -> None:
    while True:
        print(f"\n{'='*48}")
        print(f"  Welcome, {account.user_name}  |  Account: {account.account_number}")
        print(f"{'='*48}")
        print("  1. Check Balance")
        print("  2. Deposit")
        print("  3. Withdrawal")
        print("  4. Transfer")
        print("  5. Transaction History")
        print("  6. Logout")
        print(f"{'='*48}")

        choice = _read_int("  Enter your choice: ")
        if choice is None:
            continue
        match choice:
            case 1:
                try:
                    balance = bank_service.get_balance(account)
                    print(f"\n  Current balance: ${balance:.2f}")
                except RuntimeError as e:
                    print(f"  Error: {e}")
            case 2:
                amount = _read_decimal("  Enter deposit amount: $")
                if amount is None:
                    continue
                try:
                    new_balance = bank_service.deposit(account, amount)
                    print(f"  Deposit successful. New balance: ${new_balance:.2f}")
                except (ValueError, RuntimeError) as e:
                    print(f"  Error: {e}")
            case 3:
                amount = _read_decimal("  Enter withdrawal amount: $")
                if amount is None:
                    continue
                try:
                    new_balance = bank_service.withdraw(account, amount)
                    print(f"  Withdrawal successful. New balance: ${new_balance:.2f}")
                except (ValueError, RuntimeError) as e:
                    print(f"  Error: {e}")
            case 4:
                try:
                    recipient = input("  Enter recipient username: ").strip()
                    if not recipient:
                        print("  Recipient username cannot be empty.")
                        continue
                    amount = _read_decimal("  Enter transfer amount: $")
                    if amount is None:
                        continue
                    new_balance = bank_service.transfer(account, recipient, amount)
                    print(f"  Transfer successful. New balance: ${new_balance:.2f}")
                except (ValueError, RuntimeError) as e:
                    print(f"  Error: {e}")
            case 5:
                try:
                    transactions = bank_service.get_transaction_history(account)
                    print(f"\n  {'='*48}")
                    print("  Transaction History")
                    print(f"  {'='*48}")
                    if not transactions:
                        print("  No transactions yet.")
                    for t in transactions:
                        print(f"  {t.timestamp}  {t.transaction_type:<14}  ${t.amount:>10.2f}  Balance: ${t.balance_after:.2f}")
                    print(f"  {'='*48}")
                except RuntimeError as e:
                    print(f"  Error: {e}")
            case 6:
                print(f"\n  Goodbye, {account.user_name}!")
                break
            case _:
                print("  Invalid choice. Please try again.")

# ── Main Menu ──────────────────────────────────────────────────────────────────

def main() -> None:
    print("\n" + "="*48)
    print("   Welcome to the Banking System")
    print("="*48)
    try:
        db_manager.init_pool()
        db_manager.init_db()
    except Exception as e:
        print(f"Startup failed: {e}")
        return
    while True:
        print("\n===== Main Menu =====")
        print("  1. Register")
        print("  2. Login")
        print("  3. Exit")
        choice = _read_int("  Enter your choice: ")
        if choice is None:
            continue
        match choice:
            case 1:
                auth.register()
            case 2:
                account = auth.login()
                if account:
                    _banking_menu(account)
            case 3:
                print("\nExiting the system. Goodbye!")
                break
            case _:
                print("  Invalid choice. Please try again.")
if __name__ == "__main__":
    main()