🏦 Banking System
A console-based banking application developed in Python as a final course project. The system allows users to register and log in securely, manage their account balance through deposits and withdrawals, and transfer funds to other users — all backed by a MySQL database.

✨ Features

🔐 Secure password hashing using PBKDF2-HMAC-SHA256 with random salt
⚛️ Atomic SQL transactions to ensure no money is lost during transfers
🔌 MySQL connection pooling for efficient database management
🏗️ Clean 3-layer architecture separating UI, business logic, and data access
📜 Full transaction history per account
🛡️ Duplicate username and account number validation on registration


🛠️ Tech Stack
TechnologyPurposePython 3.13Core languageMySQLDatabasemysql-connector-pythonMySQL driverpython-dotenvEnvironment variable loading

📁 Project Structure
project_final_course_Banking_system/
├── .env                  ← DB credentials (never commit this)
├── .gitignore
├── config.py             ← loads environment variables
├── requirements.txt      ← project dependencies
├── README.md
└── src/
    ├── main.py           ← UI layer (menus, input, output)
    ├── auth.py           ← authentication (register, login, password hashing)
    ├── bank_service.py   ← business logic (deposit, withdraw, transfer)
    ├── db_manager.py     ← data access layer (SQL queries, connection pool)
    └── models.py         ← data classes (Account, Transaction)

⚙️ Architecture
The project follows a 3-layer architecture:
main.py          →  UI only (no SQL, no business logic)
bank_service.py  →  Business logic (validation, transactions)
db_manager.py    →  Data access (raw SQL, connection pool)
Supporting files:

auth.py — handles registration and login
models.py — plain data classes passed between layers
config.py — single place for all environment variables


🚀 Getting Started
1. Clone the repository
bashgit clone https://github.com/your-username/your-repo-name.git
cd your-repo-name
2. Create a virtual environment
bashpy -3.13 -m venv .venv
.venv\Scripts\activate
3. Install dependencies
bashpip install -r requirements.txt
4. Set up the database
Create a MySQL database and user, then create a .env file in the project root:
DB_HOST=127.0.0.1
DB_NAME=banking_system
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_PORT=3306
5. Run the app
bashpy -3.13 src/main.py
The app will automatically create the required tables on first run.

📖 Usage
===== Main Menu =====
  1. Register
  2. Login
  3. Exit
After logging in:
================================================
  Welcome, john  |  Account: ACC001
================================================
  1. Check Balance
  2. Deposit
  3. Withdrawal
  4. Transfer
  5. Transaction History
  6. Logout
================================================

🔒 Security

Passwords are hashed with PBKDF2-HMAC-SHA256 and a random 16-byte salt
Plain-text passwords are never stored in the database
.env file is excluded from version control via .gitignore
SQL queries use parameterized statements to prevent SQL injection
