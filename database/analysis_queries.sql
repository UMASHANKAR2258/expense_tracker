-- ============================================================
-- SQL Analysis Queries
-- Personal Expense Tracker and Spending Analysis System
-- ============================================================
USE expense_tracker;

-- Q1: Total income by month
SELECT
    YEAR(income_date)  AS year,
    MONTH(income_date) AS month,
    MONTHNAME(income_date) AS month_name,
    SUM(amount)        AS total_income
FROM income
WHERE user_id = 1
GROUP BY YEAR(income_date), MONTH(income_date)
ORDER BY year, month;

-- Q2: Total expense by month
SELECT
    YEAR(expense_date)  AS year,
    MONTH(expense_date) AS month,
    MONTHNAME(expense_date) AS month_name,
    SUM(amount)         AS total_expense
FROM expenses
WHERE user_id = 1
GROUP BY YEAR(expense_date), MONTH(expense_date)
ORDER BY year, month;

-- Q3: Category-wise expense
SELECT
    c.category_name,
    SUM(e.amount)  AS total_spent,
    COUNT(*)       AS num_transactions
FROM expenses e
JOIN categories c ON e.category_id = c.category_id
WHERE e.user_id = 1
GROUP BY c.category_name
ORDER BY total_spent DESC;

-- Q4: Highest expense category
SELECT
    c.category_name,
    SUM(e.amount) AS total_spent
FROM expenses e
JOIN categories c ON e.category_id = c.category_id
WHERE e.user_id = 1
GROUP BY c.category_name
ORDER BY total_spent DESC
LIMIT 1;

-- Q5: Daily expense totals
SELECT
    expense_date,
    SUM(amount) AS daily_total
FROM expenses
WHERE user_id = 1
GROUP BY expense_date
ORDER BY expense_date;

-- Q6: Monthly savings (income - expense)
SELECT
    i.year,
    i.month,
    i.month_name,
    i.total_income,
    COALESCE(e.total_expense, 0)              AS total_expense,
    (i.total_income - COALESCE(e.total_expense, 0)) AS savings,
    ROUND(((i.total_income - COALESCE(e.total_expense, 0)) / i.total_income) * 100, 2) AS savings_pct
FROM (
    SELECT YEAR(income_date) AS year, MONTH(income_date) AS month,
           MONTHNAME(income_date) AS month_name, SUM(amount) AS total_income
    FROM income WHERE user_id = 1
    GROUP BY year, month, month_name
) i
LEFT JOIN (
    SELECT YEAR(expense_date) AS year, MONTH(expense_date) AS month,
           SUM(amount) AS total_expense
    FROM expenses WHERE user_id = 1
    GROUP BY year, month
) e ON i.year = e.year AND i.month = e.month
ORDER BY i.year, i.month;

-- Q7: Months where expense exceeded budget
SELECT
    b.year, b.month,
    b.amount         AS budget_amount,
    SUM(e.amount)    AS actual_expense,
    (SUM(e.amount) - b.amount) AS over_budget_by
FROM budget b
JOIN expenses e ON b.user_id = e.user_id
    AND b.month = MONTH(e.expense_date)
    AND b.year  = YEAR(e.expense_date)
WHERE b.user_id = 1
GROUP BY b.year, b.month, b.amount
HAVING actual_expense > b.amount
ORDER BY b.year, b.month;

-- Q8: Top 5 highest single transactions
SELECT
    e.expense_date,
    c.category_name,
    e.amount,
    e.payment_mode,
    e.description
FROM expenses e
JOIN categories c ON e.category_id = c.category_id
WHERE e.user_id = 1
ORDER BY e.amount DESC
LIMIT 5;

-- Q9: Payment mode summary
SELECT
    payment_mode,
    COUNT(*)       AS num_transactions,
    SUM(amount)    AS total_amount,
    ROUND(SUM(amount) * 100.0 / (SELECT SUM(amount) FROM expenses WHERE user_id = 1), 2) AS percentage
FROM expenses
WHERE user_id = 1
GROUP BY payment_mode
ORDER BY total_amount DESC;

-- Q10: Budget vs Actual (all months)
SELECT
    b.year, b.month,
    b.amount             AS budget,
    COALESCE(SUM(e.amount), 0) AS actual,
    CASE
        WHEN COALESCE(SUM(e.amount), 0) > b.amount THEN 'EXCEEDED'
        WHEN COALESCE(SUM(e.amount), 0) > b.amount * 0.9 THEN 'NEAR LIMIT'
        ELSE 'WITHIN BUDGET'
    END AS status
FROM budget b
LEFT JOIN expenses e ON b.user_id = e.user_id
    AND b.month = MONTH(e.expense_date)
    AND b.year  = YEAR(e.expense_date)
WHERE b.user_id = 1
GROUP BY b.year, b.month, b.amount
ORDER BY b.year, b.month;
