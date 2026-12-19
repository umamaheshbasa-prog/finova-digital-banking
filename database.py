
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "banking.db"


# Connect to database
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Create database tables
def init_db():

    conn = get_connection()
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Transactions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            transaction_type TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT,
            transaction_date DATE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
                ON DELETE CASCADE,
            CHECK (transaction_type IN ('Income', 'Expense')),
            CHECK (amount > 0)
        )
    """)

    # Budget table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            month TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
                ON DELETE CASCADE,
            UNIQUE(user_id, category, month),
            CHECK (amount > 0)
        )
    """)

    conn.commit()
    conn.close()

    print("Database created successfully!")


# Add new user
def create_user(username, email, password_hash):

    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO users (username, email, password_hash)
            VALUES (?, ?, ?)
        """, (username, email, password_hash))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


# Get user details
def get_user_by_email(email):

    conn = get_connection()

    user = conn.execute("""
        SELECT * FROM users WHERE email = ?
    """, (email,)).fetchone()

    conn.close()

    return dict(user) if user else None


# Add income or expense
def add_transaction(user_id, transaction_type, category,
                    amount, description, transaction_date):

    if transaction_type not in ("Income", "Expense"):
        raise ValueError("Invalid transaction type")

    if amount <= 0:
        raise ValueError("Amount must be greater than zero")

    conn = get_connection()

    conn.execute("""
        INSERT INTO transactions
        (user_id, transaction_type, category, amount,
         description, transaction_date)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        user_id, transaction_type, category,
        amount, description, transaction_date
    ))

    conn.commit()
    conn.close()


# Get transaction history
def get_transactions(user_id):

    conn = get_connection()

    records = conn.execute("""
        SELECT * FROM transactions
        WHERE user_id = ?
        ORDER BY transaction_date DESC, id DESC
    """, (user_id,)).fetchall()

    conn.close()

    return [dict(row) for row in records]


# Calculate income, expenses and balance
def get_balance(user_id):

    conn = get_connection()

    result = conn.execute("""
        SELECT
            COALESCE(SUM(
                CASE WHEN transaction_type = 'Income'
                THEN amount ELSE 0 END
            ), 0) AS total_income,

            COALESCE(SUM(
                CASE WHEN transaction_type = 'Expense'
                THEN amount ELSE 0 END
            ), 0) AS total_expense

        FROM transactions
        WHERE user_id = ?
    """, (user_id,)).fetchone()

    conn.close()

    income = result["total_income"]
    expense = result["total_expense"]

    return {
        "income": income,
        "expense": expense,
        "balance": income - expense
    }


# Initialize database
if __name__ == "__main__":
    init_db()



# ==========================================
# BUDGET MANAGEMENT FUNCTIONS
# ==========================================

def save_budget(user_id, category, amount, month):

    if amount <= 0:
        raise ValueError("Budget must be greater than zero.")

    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO budgets (user_id, category, amount, month)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, category, month)
            DO UPDATE SET amount = excluded.amount
        """, (user_id, category, amount, month))

        conn.commit()
        return True

    finally:
        conn.close()


def get_budgets(user_id, month):

    conn = get_connection()

    records = conn.execute("""
        SELECT category, amount, month
        FROM budgets
        WHERE user_id = ? AND month = ?
        ORDER BY category
    """, (user_id, month)).fetchall()

    conn.close()

    return [dict(row) for row in records]


def get_category_expenses(user_id, month):

    conn = get_connection()

    records = conn.execute("""
        SELECT category, SUM(amount) AS spent
        FROM transactions
        WHERE user_id = ?
          AND transaction_type = 'Expense'
          AND substr(transaction_date, 1, 7) = ?
        GROUP BY category
    """, (user_id, month)).fetchall()

    conn.close()

    return {
        row["category"]: row["spent"]
        for row in records
    }
