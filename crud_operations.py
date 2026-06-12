# crud_operations.py
# Complete CRUD for all modules

from database.db_config import get_connection, close_connection
from mysql.connector import Error


# ============================================================
# USER MODULE
# ============================================================

def register_user(username, email, password, full_name):
    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        sql    = "INSERT INTO users (username, email, password, full_name) VALUES (%s,%s,%s,%s)"
        cursor.execute(sql, (username, email, password, full_name))
        conn.commit()
        print(f"✅ User '{username}' registered.")
        return cursor.lastrowid
    except Error as e:
        print(f"❌ Register error: {e}")
        return None
    finally:
        close_connection(conn, cursor)


def login_user(username, password):
    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username, password)
        )
        user = cursor.fetchone()
        if user:
            print(f"✅ Login successful. Welcome, {user['full_name']}!")
        else:
            print("❌ Invalid username or password.")
        return user
    except Error as e:
        print(f"❌ Login error: {e}")
        return None
    finally:
        close_connection(conn, cursor)


# ============================================================
# INCOME MODULE
# ============================================================

def add_income(user_id, amount, source, income_date, description=""):
    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        sql = """INSERT INTO income (user_id, amount, source, income_date, description)
                 VALUES (%s, %s, %s, %s, %s)"""
        cursor.execute(sql, (user_id, amount, source, income_date, description))
        conn.commit()
        print(f"✅ Income ₹{amount} added.")
        return cursor.lastrowid
    except Error as e:
        print(f"❌ Add income error: {e}")
        return None
    finally:
        close_connection(conn, cursor)


def get_all_income(user_id):
    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM income WHERE user_id=%s ORDER BY income_date DESC",
            (user_id,)
        )
        return cursor.fetchall()
    except Error as e:
        print(f"❌ Fetch income error: {e}")
        return []
    finally:
        close_connection(conn, cursor)


def update_income(income_id, amount, source, income_date, description):
    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        sql = """UPDATE income
                 SET amount=%s, source=%s, income_date=%s, description=%s
                 WHERE income_id=%s"""
        cursor.execute(sql, (amount, source, income_date, description, income_id))
        conn.commit()
        print(f"✅ Income ID {income_id} updated.")
    except Error as e:
        print(f"❌ Update income error: {e}")
    finally:
        close_connection(conn, cursor)


def delete_income(income_id):
    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM income WHERE income_id=%s", (income_id,))
        conn.commit()
        print(f"✅ Income ID {income_id} deleted.")
    except Error as e:
        print(f"❌ Delete income error: {e}")
    finally:
        close_connection(conn, cursor)


def get_monthly_income_summary(user_id):
    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)
        sql = """SELECT YEAR(income_date) AS year,
                        MONTH(income_date) AS month,
                        MONTHNAME(income_date) AS month_name,
                        SUM(amount) AS total_income
                 FROM income
                 WHERE user_id=%s
                 GROUP BY year, month, month_name
                 ORDER BY year, month"""
        cursor.execute(sql, (user_id,))
        return cursor.fetchall()
    except Error as e:
        print(f"❌ Monthly income error: {e}")
        return []
    finally:
        close_connection(conn, cursor)


# ============================================================
# EXPENSE MODULE
# ============================================================

def add_expense(user_id, category_id, amount, expense_date, payment_mode, description=""):
    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        sql = """INSERT INTO expenses (user_id, category_id, amount, expense_date, payment_mode, description)
                 VALUES (%s, %s, %s, %s, %s, %s)"""
        cursor.execute(sql, (user_id, category_id, amount, expense_date, payment_mode, description))
        conn.commit()
        print(f"✅ Expense ₹{amount} added.")
        return cursor.lastrowid
    except Error as e:
        print(f"❌ Add expense error: {e}")
        return None
    finally:
        close_connection(conn, cursor)


def get_all_expenses(user_id):
    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)
        sql = """SELECT e.*, c.category_name
                 FROM expenses e
                 JOIN categories c ON e.category_id = c.category_id
                 WHERE e.user_id = %s
                 ORDER BY e.expense_date DESC"""
        cursor.execute(sql, (user_id,))
        return cursor.fetchall()
    except Error as e:
        print(f"❌ Fetch expense error: {e}")
        return []
    finally:
        close_connection(conn, cursor)


def update_expense(expense_id, category_id, amount, expense_date, payment_mode, description):
    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        sql = """UPDATE expenses
                 SET category_id=%s, amount=%s, expense_date=%s,
                     payment_mode=%s, description=%s
                 WHERE expense_id=%s"""
        cursor.execute(sql, (category_id, amount, expense_date, payment_mode, description, expense_id))
        conn.commit()
        print(f"✅ Expense ID {expense_id} updated.")
    except Error as e:
        print(f"❌ Update expense error: {e}")
    finally:
        close_connection(conn, cursor)


def delete_expense(expense_id):
    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM expenses WHERE expense_id=%s", (expense_id,))
        conn.commit()
        print(f"✅ Expense ID {expense_id} deleted.")
    except Error as e:
        print(f"❌ Delete expense error: {e}")
    finally:
        close_connection(conn, cursor)


# ============================================================
# BUDGET MODULE
# ============================================================

def set_budget(user_id, month, year, amount):
    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor()
        sql = """INSERT INTO budget (user_id, month, year, amount)
                 VALUES (%s, %s, %s, %s)
                 ON DUPLICATE KEY UPDATE amount=%s"""
        cursor.execute(sql, (user_id, month, year, amount, amount))
        conn.commit()
        print(f"✅ Budget set: ₹{amount} for {month}/{year}")
    except Error as e:
        print(f"❌ Set budget error: {e}")
    finally:
        close_connection(conn, cursor)


def get_budget_vs_actual(user_id, month, year):
    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)
        # Get budget
        cursor.execute(
            "SELECT amount FROM budget WHERE user_id=%s AND month=%s AND year=%s",
            (user_id, month, year)
        )
        row = cursor.fetchone()
        budget = row['amount'] if row else 0

        # Get actual expense
        cursor.execute(
            """SELECT COALESCE(SUM(amount),0) AS actual
               FROM expenses
               WHERE user_id=%s AND MONTH(expense_date)=%s AND YEAR(expense_date)=%s""",
            (user_id, month, year)
        )
        actual = cursor.fetchone()['actual']

        result = {
            'month': month, 'year': year,
            'budget': float(budget),
            'actual': float(actual),
            'difference': float(budget) - float(actual),
            'status': 'EXCEEDED' if actual > budget else 'WITHIN BUDGET'
        }
        print(f"Budget: ₹{budget} | Actual: ₹{actual} | Status: {result['status']}")
        return result
    except Error as e:
        print(f"❌ Budget vs actual error: {e}")
        return {}
    finally:
        close_connection(conn, cursor)


# ============================================================
# CATEGORIES
# ============================================================

def get_categories():
    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM categories ORDER BY category_name")
        return cursor.fetchall()
    except Error as e:
        print(f"❌ Fetch categories error: {e}")
        return []
    finally:
        close_connection(conn, cursor)


# ============================================================
# QUICK TEST
# ============================================================
if __name__ == "__main__":
    print("\n--- Categories ---")
    for cat in get_categories():
        print(cat)

    print("\n--- Monthly Income Summary (user 1) ---")
    for row in get_monthly_income_summary(1):
        print(row)

    print("\n--- Budget Check Jan 2024 ---")
    get_budget_vs_actual(1, 1, 2024)
