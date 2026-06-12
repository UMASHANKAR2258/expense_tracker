
# app.py – Personal Expense Tracker Flask Application

from flask import Flask, render_template, request, redirect, url_for, session, flash
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from database.db_config import get_connection, close_connection
from crud_operations import (
    register_user, login_user,
    add_income, get_all_income, update_income, delete_income, get_monthly_income_summary,
    add_expense, get_all_expenses, update_expense, delete_expense,
    set_budget, get_budget_vs_actual, get_categories
)

app = Flask(__name__)
app.secret_key = 'expense_tracker_secret_2024'


# ─────────────────────── HELPERS ──────────────────────────

def login_required(f):
    from functools import wraps

    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)

    return decorated


def _get_summary(user_id):
    conn = get_connection()

    if not conn:
        return {
            'income': 0,
            'expense': 0,
            'savings': 0,
            'savings_pct': 0
        }

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT COALESCE(SUM(amount), 0) AS total FROM income WHERE user_id=%s",
            (user_id,)
        )
        income = cursor.fetchone()['total'] or 0

        cursor.execute(
            "SELECT COALESCE(SUM(amount), 0) AS total FROM expenses WHERE user_id=%s",
            (user_id,)
        )
        expense = cursor.fetchone()['total'] or 0

        income = float(income)
        expense = float(expense)
        savings = income - expense

        if income > 0:
            savings_pct = round((savings / income) * 100, 1)
        else:
            savings_pct = 0

        return {
            'income': income,
            'expense': expense,
            'savings': savings,
            'savings_pct': savings_pct
        }

    finally:
        close_connection(conn, cursor)


def _monthly_chart_data(user_id):
    conn = get_connection()

    if not conn:
        return [], [], []

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT 
                MONTHNAME(expense_date) AS m,
                MONTH(expense_date) AS mn,
                SUM(amount) AS total
            FROM expenses
            WHERE user_id=%s
            GROUP BY MONTHNAME(expense_date), MONTH(expense_date)
            ORDER BY MONTH(expense_date)
            """,
            (user_id,)
        )
        exp_rows = cursor.fetchall()

        cursor.execute(
            """
            SELECT 
                MONTHNAME(income_date) AS m,
                MONTH(income_date) AS mn,
                SUM(amount) AS total
            FROM income
            WHERE user_id=%s
            GROUP BY MONTHNAME(income_date), MONTH(income_date)
            ORDER BY MONTH(income_date)
            """,
            (user_id,)
        )
        inc_rows = cursor.fetchall()

        months = [r['m'] for r in exp_rows]
        expenses = [float(r['total']) for r in exp_rows]
        incomes = [float(r['total']) for r in inc_rows]

        return months, expenses, incomes

    finally:
        close_connection(conn, cursor)


def _category_chart_data(user_id):
    conn = get_connection()

    if not conn:
        return [], []

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT 
                c.category_name,
                SUM(e.amount) AS total
            FROM expenses e
            JOIN categories c ON e.category_id = c.category_id
            WHERE e.user_id=%s
            GROUP BY c.category_name
            ORDER BY total DESC
            """,
            (user_id,)
        )

        rows = cursor.fetchall()

        labels = [r['category_name'] for r in rows]
        data = [float(r['total']) for r in rows]

        return labels, data

    finally:
        close_connection(conn, cursor)


# ─────────────────────── AUTH ──────────────────────────

@app.route('/')
def index():
    return redirect(url_for('login'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        uid = register_user(
            request.form['username'],
            request.form['email'],
            request.form['password'],
            request.form['full_name']
        )

        if uid:
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Username/email already exists.', 'danger')

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = login_user(
            request.form['username'],
            request.form['password']
        )

        if user:
            session['user_id'] = user['user_id']
            session['username'] = user['username']
            session['full_name'] = user['full_name']
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials.', 'danger')

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))

# ─────────────────────── PROFILE ──────────────────────────

@app.route('/profile')
@login_required
def profile():
    uid = session['user_id']

    conn = get_connection()

    if not conn:
        flash('Database connection error.', 'danger')
        return redirect(url_for('dashboard'))

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT user_id, username, email, full_name, created_at
            FROM users
            WHERE user_id = %s
            """,
            (uid,)
        )
        user = cursor.fetchone()

        summary = _get_summary(uid)

    finally:
        close_connection(conn, cursor)

    return render_template(
        'profile.html',
        user=user,
        summary=summary
    )
# ─────────────────────── DASHBOARD ──────────────────────────

@app.route('/dashboard')
@login_required
def dashboard():
    uid = session['user_id']

    summary = _get_summary(uid)

    months, expenses_data, income_data = _monthly_chart_data(uid)
    cat_labels, cat_data = _category_chart_data(uid)

    all_expenses = get_all_expenses(uid)
    recent = all_expenses[:5]

    import datetime
    now = datetime.date.today()

    bva = get_budget_vs_actual(uid, now.month, now.year)

    return render_template(
        'dashboard.html',
        summary=summary,
        months=months,
        expenses_data=expenses_data,
        income_data=income_data,
        cat_labels=cat_labels,
        cat_data=cat_data,
        recent=recent,
        bva=bva
    )


# ─────────────────────── INCOME ──────────────────────────

@app.route('/income', methods=['GET', 'POST'])
@login_required
def income():
    uid = session['user_id']

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add':
            add_income(
                uid,
                request.form['amount'],
                request.form['source'],
                request.form['income_date'],
                request.form.get('description', '')
            )
            flash('Income added successfully!', 'success')

        elif action == 'edit':
            update_income(
                request.form['income_id'],
                request.form['amount'],
                request.form['source'],
                request.form['income_date'],
                request.form.get('description', '')
            )
            flash('Income updated!', 'success')

        elif action == 'delete':
            delete_income(request.form['income_id'])
            flash('Income deleted.', 'info')

        return redirect(url_for('income'))

    records = get_all_income(uid)
    summary = get_monthly_income_summary(uid)

    return render_template(
        'income.html',
        records=records,
        summary=summary
    )


# ─────────────────────── EXPENSES ──────────────────────────

@app.route('/expenses', methods=['GET', 'POST'])
@login_required
def expenses():
    uid = session['user_id']
    cats = get_categories()

    if request.method == 'POST':
        action = request.form.get('action')

        if action == 'add':
            add_expense(
                uid,
                request.form['category_id'],
                request.form['amount'],
                request.form['expense_date'],
                request.form['payment_mode'],
                request.form.get('description', '')
            )
            flash('Expense added!', 'success')

        elif action == 'edit':
            update_expense(
                request.form['expense_id'],
                request.form['category_id'],
                request.form['amount'],
                request.form['expense_date'],
                request.form['payment_mode'],
                request.form.get('description', '')
            )
            flash('Expense updated!', 'success')

        elif action == 'delete':
            delete_expense(request.form['expense_id'])
            flash('Expense deleted.', 'info')

        return redirect(url_for('expenses'))

    records = get_all_expenses(uid)

    return render_template(
        'expenses.html',
        records=records,
        cats=cats
    )


# ─────────────────────── ANALYSIS ──────────────────────────

@app.route('/analysis')
@login_required
def analysis():
    uid = session['user_id']

    conn = get_connection()

    if not conn:
        flash('Database connection error.', 'danger')
        return redirect(url_for('dashboard'))

    cursor = conn.cursor(dictionary=True)

    try:
        # Monthly savings - fixed for MySQL ONLY_FULL_GROUP_BY mode
        cursor.execute(
            """
            SELECT 
                YEAR(i.income_date) AS yr,
                MONTH(i.income_date) AS mn,
                MONTHNAME(i.income_date) AS month_name,
                SUM(i.amount) AS total_income,
                COALESCE(e.total_exp, 0) AS total_expense,
                (SUM(i.amount) - COALESCE(e.total_exp, 0)) AS savings,
                CASE
                    WHEN SUM(i.amount) > 0 THEN
                        ROUND((SUM(i.amount) - COALESCE(e.total_exp, 0)) / SUM(i.amount) * 100, 1)
                    ELSE 0
                END AS savings_pct
            FROM income i
            LEFT JOIN (
                SELECT 
                    YEAR(expense_date) AS yr,
                    MONTH(expense_date) AS mn,
                    SUM(amount) AS total_exp
                FROM expenses
                WHERE user_id=%s
                GROUP BY YEAR(expense_date), MONTH(expense_date)
            ) e 
            ON YEAR(i.income_date) = e.yr 
            AND MONTH(i.income_date) = e.mn
            WHERE i.user_id=%s
            GROUP BY 
                YEAR(i.income_date),
                MONTH(i.income_date),
                MONTHNAME(i.income_date),
                e.total_exp
            ORDER BY 
                YEAR(i.income_date),
                MONTH(i.income_date)
            """,
            (uid, uid)
        )
        monthly = cursor.fetchall()

        # Category analysis
        cursor.execute(
            """
            SELECT 
                c.category_name,
                SUM(e.amount) AS total,
                COUNT(*) AS transactions,
                CASE
                    WHEN (SELECT SUM(amount) FROM expenses WHERE user_id=%s) > 0 THEN
                        ROUND(SUM(e.amount) * 100 / (SELECT SUM(amount) FROM expenses WHERE user_id=%s), 1)
                    ELSE 0
                END AS pct
            FROM expenses e
            JOIN categories c ON e.category_id = c.category_id
            WHERE e.user_id=%s
            GROUP BY c.category_name
            ORDER BY total DESC
            """,
            (uid, uid, uid)
        )
        categories = cursor.fetchall()

        # Payment mode analysis
        cursor.execute(
            """
            SELECT 
                payment_mode,
                SUM(amount) AS total,
                COUNT(*) AS transactions,
                CASE
                    WHEN (SELECT SUM(amount) FROM expenses WHERE user_id=%s) > 0 THEN
                        ROUND(SUM(amount) * 100 / (SELECT SUM(amount) FROM expenses WHERE user_id=%s), 1)
                    ELSE 0
                END AS pct
            FROM expenses
            WHERE user_id=%s
            GROUP BY payment_mode
            ORDER BY total DESC
            """,
            (uid, uid, uid)
        )
        payment_modes = cursor.fetchall()

        # Budget vs actual
        cursor.execute(
            """
            SELECT 
                b.month,
                b.year,
                b.amount AS budget,
                COALESCE(SUM(e.amount), 0) AS actual,
                CASE
                    WHEN COALESCE(SUM(e.amount), 0) > b.amount THEN 'EXCEEDED'
                    ELSE 'OK'
                END AS status
            FROM budget b
            LEFT JOIN expenses e ON b.user_id = e.user_id
                AND b.month = MONTH(e.expense_date)
                AND b.year = YEAR(e.expense_date)
            WHERE b.user_id=%s
            GROUP BY b.month, b.year, b.amount
            ORDER BY b.year, b.month
            """,
            (uid,)
        )
        budget_data = cursor.fetchall()

        # Top 5 transactions
        cursor.execute(
            """
            SELECT 
                e.expense_date,
                c.category_name,
                e.amount,
                e.payment_mode,
                e.description
            FROM expenses e
            JOIN categories c ON e.category_id = c.category_id
            WHERE e.user_id=%s
            ORDER BY e.amount DESC
            LIMIT 5
            """,
            (uid,)
        )
        top5 = cursor.fetchall()

        summary = _get_summary(uid)

    finally:
        close_connection(conn, cursor)

    return render_template(
        'analysis.html',
        monthly=monthly,
        categories=categories,
        payment_modes=payment_modes,
        budget_data=budget_data,
        top5=top5,
        summary=summary
    )


# ─────────────────────── YEARLY REPORT ──────────────────────────

@app.route('/yearly-report')
@login_required
def yearly_report():
    uid = session['user_id']

    conn = get_connection()

    if not conn:
        flash('Database connection error.', 'danger')
        return redirect(url_for('dashboard'))

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT 
                y.year,
                COALESCE(y.total_income, 0) AS total_income,
                COALESCE(e.total_expense, 0) AS total_expense,
                COALESCE(y.total_income, 0) - COALESCE(e.total_expense, 0) AS savings,
                CASE
                    WHEN COALESCE(y.total_income, 0) > 0 THEN
                        ROUND(
                            (COALESCE(y.total_income, 0) - COALESCE(e.total_expense, 0)) 
                            / COALESCE(y.total_income, 0) * 100, 1
                        )
                    ELSE 0
                END AS savings_percentage
            FROM
            (
                SELECT 
                    YEAR(income_date) AS year,
                    SUM(amount) AS total_income
                FROM income
                WHERE user_id = %s
                GROUP BY YEAR(income_date)
            ) y
            LEFT JOIN
            (
                SELECT 
                    YEAR(expense_date) AS year,
                    SUM(amount) AS total_expense
                FROM expenses
                WHERE user_id = %s
                GROUP BY YEAR(expense_date)
            ) e
            ON y.year = e.year
            ORDER BY y.year
            """,
            (uid, uid)
        )

        yearly_data = cursor.fetchall()

    finally:
        close_connection(conn, cursor)

    return render_template(
        'yearly_report.html',
        yearly_data=yearly_data
    )


# ─────────────────────── BUDGET ──────────────────────────

@app.route('/budget', methods=['GET', 'POST'])
@login_required
def budget():
    uid = session['user_id']

    if request.method == 'POST':
        set_budget(
            uid,
            int(request.form['month']),
            int(request.form['year']),
            float(request.form['amount'])
        )
        flash('Budget saved!', 'success')
        return redirect(url_for('budget'))

    conn = get_connection()

    if not conn:
        flash('Database connection error.', 'danger')
        return redirect(url_for('dashboard'))

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM budget WHERE user_id=%s ORDER BY year, month",
            (uid,)
        )
        budgets = cursor.fetchall()

    finally:
        close_connection(conn, cursor)

    return render_template(
        'budget.html',
        budgets=budgets
    )


# ─────────────────────── RUN ──────────────────────────

if __name__ == '__main__':
    app.run(debug=True, port=5000)
