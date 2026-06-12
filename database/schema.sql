-- ============================================================
-- Personal Expense Tracker and Spending Analysis System
-- Database Schema - MySQL
-- ============================================================

CREATE DATABASE IF NOT EXISTS expense_tracker;
USE expense_tracker;

-- ============================================================
-- TABLE 1: users
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    user_id     INT AUTO_INCREMENT PRIMARY KEY,
    username    VARCHAR(50)  NOT NULL UNIQUE,
    email       VARCHAR(100) NOT NULL UNIQUE,
    password    VARCHAR(255) NOT NULL,
    full_name   VARCHAR(100) NOT NULL,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- TABLE 2: categories
-- ============================================================
CREATE TABLE IF NOT EXISTS categories (
    category_id   INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(50) NOT NULL UNIQUE
);

-- ============================================================
-- TABLE 3: income
-- ============================================================
CREATE TABLE IF NOT EXISTS income (
    income_id    INT AUTO_INCREMENT PRIMARY KEY,
    user_id      INT NOT NULL,
    amount       DECIMAL(10,2) NOT NULL,
    source       VARCHAR(100) NOT NULL,
    income_date  DATE NOT NULL,
    description  TEXT,
    created_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- ============================================================
-- TABLE 4: expenses
-- ============================================================
CREATE TABLE IF NOT EXISTS expenses (
    expense_id   INT AUTO_INCREMENT PRIMARY KEY,
    user_id      INT NOT NULL,
    category_id  INT NOT NULL,
    amount       DECIMAL(10,2) NOT NULL,
    expense_date DATE NOT NULL,
    payment_mode ENUM('Cash','UPI','Card','Net Banking','Cheque') NOT NULL,
    description  TEXT,
    created_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)     REFERENCES users(user_id)      ON DELETE CASCADE,
    FOREIGN KEY (category_id) REFERENCES categories(category_id)
);

-- ============================================================
-- TABLE 5: budget
-- ============================================================
CREATE TABLE IF NOT EXISTS budget (
    budget_id   INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT NOT NULL,
    month       INT  NOT NULL CHECK (month BETWEEN 1 AND 12),
    year        INT  NOT NULL,
    amount      DECIMAL(10,2) NOT NULL,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_budget (user_id, month, year),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- ============================================================
-- SAMPLE DATA
-- ============================================================

-- Categories
INSERT INTO categories (category_name) VALUES
('Food'), ('Travel'), ('Rent'), ('Shopping'),
('Education'), ('Medical'), ('Bills'), ('Entertainment'),
('Savings'), ('Others');

-- Users (passwords are plain text for demo; use hashed in production)
INSERT INTO users (username, email, password, full_name) VALUES
('ravi_kumar',  'ravi@example.com',  'ravi@123',    'Ravi Kumar'),
('priya_s',     'priya@example.com', 'priya@123',   'Priya Sharma'),
('arjun_m',     'arjun@example.com', 'arjun@123',   'Arjun Mehta');

-- Income records (user_id=1: Ravi, 6 months)
INSERT INTO income (user_id, amount, source, income_date, description) VALUES
(1, 45000, 'Salary',     '2024-01-01', 'January salary'),
(1, 45000, 'Salary',     '2024-02-01', 'February salary'),
(1, 45000, 'Salary',     '2024-03-01', 'March salary'),
(1, 47000, 'Salary',     '2024-04-01', 'April salary with increment'),
(1, 47000, 'Salary',     '2024-05-01', 'May salary'),
(1, 47000, 'Salary',     '2024-06-01', 'June salary'),
(1,  5000, 'Freelance',  '2024-02-15', 'Website design project'),
(1,  8000, 'Freelance',  '2024-04-20', 'Logo design project'),
(1,  3000, 'Interest',   '2024-03-31', 'Bank FD interest'),
(2, 38000, 'Salary',     '2024-01-01', 'January salary'),
(2, 38000, 'Salary',     '2024-02-01', 'February salary'),
(2, 38000, 'Salary',     '2024-03-01', 'March salary');

-- Expenses (user_id=1: Ravi, diverse months and categories)
INSERT INTO expenses (user_id, category_id, amount, expense_date, payment_mode, description) VALUES
-- January
(1, 1,  4500, '2024-01-03', 'UPI',         'Groceries and dining'),
(1, 3, 12000, '2024-01-05', 'Net Banking', 'Monthly rent'),
(1, 7,  1800, '2024-01-10', 'UPI',         'Electricity bill'),
(1, 7,   600, '2024-01-12', 'UPI',         'Internet bill'),
(1, 2,  1200, '2024-01-15', 'Cash',        'Auto and cab fares'),
(1, 4,  2500, '2024-01-20', 'Card',        'Clothes shopping'),
(1, 8,   800, '2024-01-25', 'Cash',        'Movie tickets'),
(1, 1,  1800, '2024-01-28', 'UPI',         'Restaurant dinner'),

-- February
(1, 1,  5200, '2024-02-02', 'UPI',         'Monthly groceries'),
(1, 3, 12000, '2024-02-05', 'Net Banking', 'Monthly rent'),
(1, 7,  1900, '2024-02-10', 'UPI',         'Electricity + water'),
(1, 2,  3500, '2024-02-14', 'Card',        'Valentine trip to Pondicherry'),
(1, 4,  4200, '2024-02-18', 'Card',        'Laptop accessories'),
(1, 5,  2000, '2024-02-20', 'UPI',         'Online course'),
(1, 8,  1500, '2024-02-24', 'Cash',        'Concert tickets'),
(1, 1,  1600, '2024-02-27', 'UPI',         'Food delivery'),

-- March
(1, 1,  4800, '2024-03-01', 'UPI',         'Groceries'),
(1, 3, 12000, '2024-03-05', 'Net Banking', 'Monthly rent'),
(1, 7,  2100, '2024-03-08', 'UPI',         'Bills'),
(1, 6,  3500, '2024-03-12', 'Card',        'Doctor consultation + medicines'),
(1, 2,  2800, '2024-03-16', 'Cash',        'Weekend trip'),
(1, 5,  3000, '2024-03-20', 'UPI',         'Books and study material'),
(1, 4,  1800, '2024-03-25', 'Card',        'Shoes'),
(1, 8,   900, '2024-03-29', 'Cash',        'OTT subscriptions'),

-- April
(1, 1,  5100, '2024-04-02', 'UPI',         'Groceries and snacks'),
(1, 3, 12000, '2024-04-05', 'Net Banking', 'Monthly rent'),
(1, 7,  1700, '2024-04-09', 'UPI',         'Bills'),
(1, 2,  6500, '2024-04-13', 'Card',        'Flight tickets'),
(1, 4,  3200, '2024-04-18', 'Card',        'Online shopping - Amazon'),
(1, 8,  2200, '2024-04-22', 'Cash',        'Birthday party'),
(1, 6,  1500, '2024-04-26', 'UPI',         'Pharmacy'),
(1, 9,  5000, '2024-04-30', 'Net Banking', 'Savings deposit'),

-- May
(1, 1,  4600, '2024-05-03', 'UPI',         'Groceries'),
(1, 3, 12000, '2024-05-05', 'Net Banking', 'Monthly rent'),
(1, 7,  2000, '2024-05-10', 'UPI',         'Bills'),
(1, 2,  1500, '2024-05-14', 'Cash',        'Local travel'),
(1, 5,  4500, '2024-05-19', 'Card',        'Certification exam fee'),
(1, 4,  2800, '2024-05-23', 'Card',        'Kurtas for festival'),
(1, 8,  1200, '2024-05-27', 'Cash',        'Outing with friends'),
(1, 9,  5000, '2024-05-31', 'Net Banking', 'Savings deposit'),

-- June
(1, 1,  5500, '2024-06-02', 'UPI',         'Groceries + mango season!'),
(1, 3, 12000, '2024-06-05', 'Net Banking', 'Monthly rent'),
(1, 7,  2400, '2024-06-09', 'UPI',         'Bills - AC usage'),
(1, 2,  4200, '2024-06-13', 'Card',        'Road trip fuel + toll'),
(1, 4,  3600, '2024-06-18', 'Card',        'Monsoon shopping'),
(1, 10, 1000, '2024-06-22', 'Cash',        'Miscellaneous'),
(1, 8,  1800, '2024-06-26', 'UPI',         'Streaming + gaming'),
(1, 9,  5000, '2024-06-30', 'Net Banking', 'Savings deposit');

-- Budget (user_id=1: monthly budgets)
INSERT INTO budget (user_id, month, year, amount) VALUES
(1, 1, 2024, 35000),
(1, 2, 2024, 35000),
(1, 3, 2024, 35000),
(1, 4, 2024, 38000),
(1, 5, 2024, 38000),
(1, 6, 2024, 38000);
