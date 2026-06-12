# ============================================================
# PERSONAL EXPENSE TRACKER AND SPENDING ANALYSIS SYSTEM
# Complete Project Report
# MCA Final Year / Minor Project
# ============================================================


## 1. PROJECT OVERVIEW
─────────────────────────────────────────────────────────────
Title     : Personal Expense Tracker and Spending Analysis System
Domain    : Data Analytics / Full-Stack Web Development
Tech Stack: Python, Flask, MySQL, Pandas, NumPy, Matplotlib, Power BI, Bootstrap 5
Target    : MCA College Submission / Data Analyst Portfolio


## 2. HOW THIS PROJECT RELATES TO DATA ANALYST ROLE
─────────────────────────────────────────────────────────────

Step 1 – DATA COLLECTION
  • Users enter income and expenses through a Flask web form.
  • Data is stored in a structured MySQL relational database.
  • Multiple fields are captured: amount, date, category, payment mode, description.

Step 2 – DATA STORAGE
  • MySQL database with 5 normalized tables.
  • Primary keys, foreign keys, and constraints ensure data integrity.
  • CRUD operations maintain clean records.

Step 3 – DATA CLEANING
  • Pandas handles null values: fillna(0) for missing expense data in monthly joins.
  • Date parsing: parse_dates=['expense_date'] in read_sql.
  • Type casting: float() conversions for decimal values from MySQL.

Step 4 – DATA TRANSFORMATION
  • Month/year/day columns extracted from date fields using dt accessor.
  • Group-by aggregations: monthly totals, category totals, payment mode totals.
  • Percentage calculations: savings rate, category share, payment mode share.
  • Rolling averages: 7-day moving average for daily spending.

Step 5 – SQL ANALYSIS
  • 10 analytical SQL queries covering every business question.
  • Joins between expenses and categories for meaningful labels.
  • Subqueries for percentage calculations.
  • CASE statements for budget status logic.

Step 6 – PYTHON PANDAS ANALYSIS
  • 12 analysis functions covering all required metrics.
  • Groupby, merge, agg, pct_change, rolling operations.
  • Auto-generated text insights from computed values.

Step 7 – DATA VISUALIZATION
  • Matplotlib charts: bar, pie, line, donut.
  • Chart.js charts rendered in Flask dashboard.
  • All charts saved as PNG files for Power BI import.

Step 8 – POWER BI DASHBOARD
  • CSV exports feed directly into Power BI.
  • Cards, bar charts, pie charts, line charts, slicers all configured.

Step 9 – BUSINESS INSIGHTS
  • "Most spending in Food category"
  • "Expense increased/decreased by X% vs last month"
  • "Savings rate is X% — target 20%"
  • "Budget exceeded by ₹X in month Y"
  • "UPI is the most used payment mode"

Step 10 – REPORT GENERATION
  • Analysis report page in Flask shows all computed insights.
  • CSV exports for Excel/Power BI reporting.
  • Matplotlib charts saved as image files.


## 3. PROJECT ARCHITECTURE
─────────────────────────────────────────────────────────────

  Browser (HTML/CSS/Bootstrap/JS)
       │
       ▼
  Flask Web Server (app.py)
       │
       ├── Templates (Jinja2 HTML)
       ├── CRUD Operations (crud_operations.py)
       │        │
       │        ▼
       │   MySQL Database (expense_tracker)
       │
       └── Analysis Module (analysis/expense_analysis.py)
                │
                ├── Pandas DataFrames
                ├── Matplotlib Charts → PNG files
                └── CSV Exports → Power BI


## 4. FOLDER STRUCTURE
─────────────────────────────────────────────────────────────

expense_tracker/
├── app.py                          ← Flask main application
├── crud_operations.py              ← All CRUD functions
├── requirements.txt                ← pip packages
│
├── database/
│   ├── db_config.py               ← DB connection
│   ├── schema.sql                 ← Tables + sample data
│   └── analysis_queries.sql       ← All SQL queries
│
├── analysis/
│   └── expense_analysis.py        ← Pandas + Matplotlib analysis
│
├── templates/
│   ├── base.html                  ← Layout (sidebar, topbar)
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html             ← Charts via Chart.js
│   ├── income.html
│   ├── expenses.html
│   ├── budget.html
│   └── analysis.html             ← Full analysis report
│
├── static/
│   ├── css/                       ← Custom CSS (optional)
│   └── js/                        ← Custom JS (optional)
│
├── exports/
│   ├── expenses_export.csv        ← For Power BI
│   ├── income_export.csv          ← For Power BI
│   └── charts/
│       ├── monthly_income_expense.png
│       ├── category_pie.png
│       ├── daily_trend.png
│       ├── payment_donut.png
│       └── budget_vs_actual.png
│
└── reports/
    └── project_report.md          ← This file


## 5. DATABASE DESIGN (ER DIAGRAM DESCRIPTION)
─────────────────────────────────────────────────────────────

ENTITY: users
  Attributes: user_id (PK), username, email, password, full_name, created_at
  Relationships: one user → many income records
                 one user → many expense records
                 one user → many budget records

ENTITY: categories
  Attributes: category_id (PK), category_name
  Relationships: one category → many expense records

ENTITY: income
  Attributes: income_id (PK), user_id (FK), amount, source, income_date, description
  Foreign Key: user_id → users.user_id

ENTITY: expenses
  Attributes: expense_id (PK), user_id (FK), category_id (FK),
              amount, expense_date, payment_mode, description
  Foreign Keys: user_id → users.user_id
                category_id → categories.category_id

ENTITY: budget
  Attributes: budget_id (PK), user_id (FK), month, year, amount
  Foreign Key: user_id → users.user_id
  Unique Constraint: (user_id, month, year)

ER RELATIONSHIPS:
  users      ──< income    (one-to-many)
  users      ──< expenses  (one-to-many)
  users      ──< budget    (one-to-many)
  categories ──< expenses  (one-to-many)


## 6. POWER BI DASHBOARD – STEP BY STEP GUIDE
─────────────────────────────────────────────────────────────

STEP 1: Export Data from Python
  Run in Python terminal:
    from analysis.expense_analysis import load_data, export_to_csv
    expenses_df, income_df = load_data(1)
    export_to_csv(expenses_df, income_df)
  This creates: exports/expenses_export.csv, exports/income_export.csv

STEP 2: Open Power BI Desktop
  • Download free from: https://powerbi.microsoft.com/desktop

STEP 3: Load Data
  Home → Get Data → Text/CSV
  Load both:
    • expenses_export.csv
    • income_export.csv
  Click "Transform Data" → ensure data types are correct:
    • expense_date / income_date → Date type
    • amount → Decimal Number type

STEP 4: Create Calculated Columns (DAX)
  In expenses_export table, add:
    Month Name = FORMAT([expense_date], "MMM YYYY")
    Month Num  = MONTH([expense_date])
    Year       = YEAR([expense_date])

  In income_export table:
    Month Name = FORMAT([income_date], "MMM YYYY")

STEP 5: Create Measures (DAX)
  New Measure in expenses_export:
    Total Expense   = SUM(expenses_export[amount])
    Avg Daily Spend = AVERAGEX(VALUES(expenses_export[expense_date]),
                               CALCULATE(SUM(expenses_export[amount])))

  New Measure in income_export:
    Total Income = SUM(income_export[amount])

  New Measure (either table):
    Total Savings  = [Total Income] - [Total Expense]
    Savings Pct    = DIVIDE([Total Savings],[Total Income],0) * 100

STEP 6: Build Report Page – "Overview Dashboard"
  ┌─────────────────────────────────────────────────┐
  │  CARD: Total Income   CARD: Total Expense       │
  │  CARD: Total Savings  CARD: Savings %           │
  ├─────────────────────────────────────────────────┤
  │  BAR CHART: Monthly Expense                     │
  │  X-axis: Month Name, Y-axis: Total Expense      │
  ├─────────────────────────────────────────────────┤
  │  PIE CHART: Category-wise Expense               │
  │  Legend: category_name, Values: amount          │
  └─────────────────────────────────────────────────┘

STEP 7: Build Report Page – "Detailed Analysis"
  ┌─────────────────────────────────────────────────┐
  │  LINE CHART: Daily Spending Trend               │
  │  X: expense_date, Y: Total Expense             │
  ├─────────────────────────────────────────────────┤
  │  CLUSTERED BAR: Budget vs Actual (manual table) │
  │  DONUT: Payment Mode breakdown                  │
  └─────────────────────────────────────────────────┘

STEP 8: Add Slicers
  Add 3 Slicer visuals:
    • Slicer 1: Month Name (from expenses table)
    • Slicer 2: category_name
    • Slicer 3: payment_mode

STEP 9: Format Cards
  For each Card visual:
    • Callout value → Bold, 28pt, color by type (green/red/blue/orange)
    • Category label → 10pt, gray
    • Background → white with light border

STEP 10: Publish
  File → Save As → .pbix file
  (Optional) Home → Publish → Power BI Service (requires account)


## 7. SETUP AND RUN INSTRUCTIONS
─────────────────────────────────────────────────────────────

STEP 1: Install MySQL and create database
  mysql -u root -p
  source database/schema.sql

STEP 2: Update DB password in database/db_config.py
  DB_CONFIG = {
      'password': 'YOUR_MYSQL_PASSWORD',   ← change this
      ...
  }

STEP 3: Install Python packages
  pip install -r requirements.txt

STEP 4: Run Flask application
  python app.py

STEP 5: Open browser
  http://localhost:5000
  Login with: ravi_kumar / ravi@123

STEP 6: Run Pandas analysis (optional, for charts + CSV)
  python analysis/expense_analysis.py


## 8. VIVA QUESTIONS AND ANSWERS
─────────────────────────────────────────────────────────────

Q1. What is the objective of this project?
A: This project helps users track their daily income and expenses,
   analyze spending patterns using Python Pandas, visualize trends
   using Matplotlib and Power BI, and generate business insights
   to improve financial decisions.

Q2. What is normalization? What normal form does your database follow?
A: Normalization is the process of organizing a database to reduce
   redundancy and improve data integrity. This project follows 3NF
   (Third Normal Form): each table has a primary key, no partial
   dependencies, and no transitive dependencies. For example,
   category_name is stored in a separate 'categories' table instead
   of repeating it in every expense row.

Q3. What is a foreign key? Where is it used in your project?
A: A foreign key is a column that references the primary key of
   another table to establish a relationship. In this project:
   expenses.user_id references users.user_id,
   expenses.category_id references categories.category_id,
   income.user_id references users.user_id,
   budget.user_id references users.user_id.

Q4. What Python libraries are used and why?
A: • pandas   – for loading, cleaning, and analyzing data in DataFrames
   • numpy    – for numerical operations like arrays and averages
   • matplotlib – for creating charts: bar, pie, line, donut
   • flask    – for the web framework (routes, templates, sessions)
   • mysql-connector-python – for connecting Python to MySQL

Q5. What is a DataFrame in Pandas?
A: A DataFrame is a 2-dimensional labeled data structure similar to
   an Excel spreadsheet or SQL table. It has rows and columns.
   In this project, expenses_df holds all expense records loaded
   from MySQL using pd.read_sql().

Q6. Explain the monthly savings calculation.
A: Monthly savings = Total Income – Total Expense for that month.
   Savings percentage = (Savings / Income) * 100.
   This is computed using a Pandas merge of the monthly income
   and monthly expense DataFrames, joined on year and month columns.

Q7. What is pct_change() in Pandas?
A: pct_change() computes the percentage change between the current
   and previous row. In this project it is used on monthly expense
   totals to calculate month-on-month expense change.
   Example: Jan=25000, Feb=28000 → pct_change = 12%

Q8. How does the budget vs actual comparison work?
A: The budget table stores user-defined monthly budget amounts.
   The system queries actual expenses for the same month/year from
   the expenses table. If actual > budget, status is EXCEEDED and
   a warning is shown to the user. A progress bar visual in the
   dashboard shows how much of the budget has been used.

Q9. What is a rolling average? How is it used here?
A: A rolling average (moving average) calculates the mean over a
   sliding window of N data points. In this project, a 7-day
   rolling average is computed on daily spending to smooth out
   daily fluctuations and show the underlying trend.
   Code: daily['7day_avg'] = daily['daily_total'].rolling(7).mean()

Q10. What is the difference between GROUP BY in SQL and groupby in Pandas?
A: Both aggregate data by a key. SQL GROUP BY works on database
   tables with queries. Pandas groupby works on in-memory DataFrames.
   Example SQL: SELECT category, SUM(amount) FROM expenses GROUP BY category
   Example Pandas: df.groupby('category_name')['amount'].sum()

Q11. What is session management in Flask?
A: Flask sessions store user-specific data between HTTP requests.
   In this project, session stores user_id, username, and full_name
   after login. It uses a secret key for encryption. session.clear()
   on logout removes all session data.

Q12. What are the payment modes tracked?
A: Cash, UPI (Unified Payments Interface), Card (Debit/Credit),
   Net Banking, and Cheque. The analysis shows which mode is used
   most frequently and contributes most to total spending.

Q13. Why is ON DELETE CASCADE used in foreign keys?
A: ON DELETE CASCADE means when a parent record is deleted (e.g., a user),
   all related child records (their income, expenses, budgets) are
   automatically deleted. This maintains referential integrity and
   prevents orphan records in the database.

Q14. How does this project demonstrate Data Analyst skills?
A: It covers the complete data analytics workflow:
   Collection (web form) → Storage (MySQL) → Cleaning (Pandas)
   → Transformation (groupby, merge, pct_change) → SQL Analysis
   (10 queries) → Python Analysis (12 functions) → Visualization
   (Matplotlib + Chart.js) → Dashboard (Power BI) → Insights
   (auto-generated text) → Export (CSV for reporting).

Q15. What business insights does this system generate?
A: Examples:
   "Most spending in Food category (28.4%)"
   "Expense increased by 12% compared to last month"
   "You saved 22.1% of your income this month - great job!"
   "Budget exceeded by ₹3,200 in February"
   "UPI is the most used payment mode (45% of transactions)"
   "Average daily spending is ₹612"
   "Travel expense spiked in April due to flight tickets"


## 9. EXPECTED PROJECT OUTCOMES
─────────────────────────────────────────────────────────────
1. Fully working Flask web application with login, CRUD
2. MySQL database with 5 normalized tables and sample data
3. Python Pandas analysis generating 12 metrics
4. 5 Matplotlib charts saved as PNG files
5. CSV exports ready for Power BI import
6. Power BI dashboard with 8+ visuals and 3 slicers
7. Auto-generated business insights


## 10. CONCLUSION
─────────────────────────────────────────────────────────────
This project successfully demonstrates all core competencies of a
Data Analyst role: structured data collection, relational database
design, SQL querying, Python-based data analysis, visualization,
and dashboard creation. The system provides meaningful financial
insights that can help users make better spending decisions.
