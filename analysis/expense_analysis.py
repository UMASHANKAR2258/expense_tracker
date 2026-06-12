# analysis/expense_analysis.py
# Full Data Analysis using Pandas + NumPy

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from database.db_config import get_connection, close_connection

EXPORT_DIR = os.path.join(os.path.dirname(__file__), '..', 'exports')
os.makedirs(EXPORT_DIR, exist_ok=True)

PLOT_DIR = os.path.join(os.path.dirname(__file__), '..', 'exports', 'charts')
os.makedirs(PLOT_DIR, exist_ok=True)

COLORS = ['#2563EB','#16A34A','#DC2626','#D97706','#7C3AED',
          '#DB2777','#0891B2','#65A30D','#EA580C','#6B7280']


# ─────────────────────────────────────────────
# DATA LOADING
# ─────────────────────────────────────────────

def load_data(user_id=1):
    """Load expenses and income into DataFrames."""
    conn = get_connection()
    if not conn:
        print("❌ Cannot connect to database.")
        return None, None

    try:
        expenses_df = pd.read_sql(
            """SELECT e.expense_id, e.amount, e.expense_date,
                      e.payment_mode, e.description,
                      c.category_name
               FROM expenses e
               JOIN categories c ON e.category_id = c.category_id
               WHERE e.user_id = %s""",
            conn, params=(user_id,), parse_dates=['expense_date']
        )

        income_df = pd.read_sql(
            "SELECT * FROM income WHERE user_id = %s",
            conn, params=(user_id,), parse_dates=['income_date']
        )
    finally:
        close_connection(conn)

    # Add time columns
    for df, col in [(expenses_df, 'expense_date'), (income_df, 'income_date')]:
        df['month']      = df[col].dt.month
        df['year']       = df[col].dt.year
        df['month_name'] = df[col].dt.strftime('%b')
        df['day']        = df[col].dt.day

    return expenses_df, income_df


# ─────────────────────────────────────────────
# ANALYSIS FUNCTIONS
# ─────────────────────────────────────────────

def summary_stats(expenses_df, income_df):
    total_income  = income_df['amount'].sum()
    total_expense = expenses_df['amount'].sum()
    total_savings = total_income - total_expense
    savings_pct   = (total_savings / total_income * 100) if total_income else 0
    avg_daily     = expenses_df.groupby('expense_date')['amount'].sum().mean()

    print("\n" + "="*50)
    print("       PERSONAL EXPENSE TRACKER - SUMMARY")
    print("="*50)
    print(f"  Total Income   : ₹{total_income:,.2f}")
    print(f"  Total Expense  : ₹{total_expense:,.2f}")
    print(f"  Total Savings  : ₹{total_savings:,.2f}")
    print(f"  Savings %      : {savings_pct:.1f}%")
    print(f"  Avg Daily Spend: ₹{avg_daily:,.2f}")
    print("="*50)

    return {
        'total_income':  total_income,
        'total_expense': total_expense,
        'total_savings': total_savings,
        'savings_pct':   round(savings_pct, 2),
        'avg_daily':     round(avg_daily, 2)
    }


def monthly_analysis(expenses_df, income_df):
    """Month-on-month income, expense, savings."""
    monthly_exp = (expenses_df.groupby(['year','month','month_name'])['amount']
                   .sum().reset_index().rename(columns={'amount':'expense'}))
    monthly_inc = (income_df.groupby(['year','month','month_name'])['amount']
                   .sum().reset_index().rename(columns={'amount':'income'}))

    monthly = pd.merge(monthly_inc, monthly_exp, on=['year','month','month_name'], how='outer').fillna(0)
    monthly['savings']     = monthly['income'] - monthly['expense']
    monthly['savings_pct'] = (monthly['savings'] / monthly['income'] * 100).round(2)
    monthly = monthly.sort_values(['year','month']).reset_index(drop=True)

    # MoM change
    monthly['expense_change'] = monthly['expense'].pct_change() * 100

    print("\n--- Monthly Analysis ---")
    print(monthly[['month_name','income','expense','savings','savings_pct','expense_change']].to_string(index=False))
    return monthly


def category_analysis(expenses_df):
    """Category-wise spending."""
    cat = (expenses_df.groupby('category_name')['amount']
           .agg(['sum','count','mean'])
           .rename(columns={'sum':'total','count':'transactions','mean':'avg_per_txn'})
           .sort_values('total', ascending=False)
           .reset_index())
    cat['percentage'] = (cat['total'] / cat['total'].sum() * 100).round(2)

    print("\n--- Category-wise Expense ---")
    print(cat.to_string(index=False))

    top_cat = cat.iloc[0]['category_name']
    print(f"\n💡 Insight: Most spending in '{top_cat}' category "
          f"(₹{cat.iloc[0]['total']:,.2f}, {cat.iloc[0]['percentage']}%)")
    return cat


def daily_trend(expenses_df):
    """Daily spending trend."""
    daily = (expenses_df.groupby('expense_date')['amount']
             .sum().reset_index().rename(columns={'amount':'daily_total'}))
    daily['7day_avg'] = daily['daily_total'].rolling(7, min_periods=1).mean().round(2)

    peak_day = daily.loc[daily['daily_total'].idxmax()]
    print(f"\n💡 Insight: Peak spending day was {peak_day['expense_date'].date()} "
          f"with ₹{peak_day['daily_total']:,.2f}")
    return daily


def payment_mode_analysis(expenses_df):
    """Payment mode breakdown."""
    pm = (expenses_df.groupby('payment_mode')['amount']
          .agg(['sum','count'])
          .rename(columns={'sum':'total','count':'transactions'})
          .sort_values('total', ascending=False)
          .reset_index())
    pm['percentage'] = (pm['total'] / pm['total'].sum() * 100).round(2)

    print("\n--- Payment Mode Summary ---")
    print(pm.to_string(index=False))

    top_mode = pm.iloc[0]['payment_mode']
    print(f"\n💡 Insight: '{top_mode}' is the most used payment mode "
          f"({pm.iloc[0]['percentage']}% of total spending)")
    return pm


def generate_insights(expenses_df, income_df, stats):
    """Auto-generate business insights."""
    monthly = monthly_analysis(expenses_df, income_df)
    cat     = category_analysis(expenses_df)

    insights = []

    # Savings insight
    if stats['savings_pct'] >= 20:
        insights.append(f"✅ Great job! You saved {stats['savings_pct']:.1f}% of your income.")
    else:
        insights.append(f"⚠️  Savings rate is {stats['savings_pct']:.1f}%. Target at least 20%.")

    # Top category
    top_cat = cat.iloc[0]
    insights.append(f"📊 Most spending in '{top_cat['category_name']}': ₹{top_cat['total']:,.2f} ({top_cat['percentage']}%)")

    # Avg daily
    insights.append(f"📅 Average daily spending: ₹{stats['avg_daily']:,.2f}")

    # MoM change (last two months)
    if len(monthly) >= 2:
        last_change = monthly.iloc[-1]['expense_change']
        if pd.notna(last_change):
            direction = "increased" if last_change > 0 else "decreased"
            insights.append(f"📈 Expense {direction} by {abs(last_change):.1f}% compared to last month.")

    # Payment mode
    pm = payment_mode_analysis(expenses_df)
    top_pm = pm.iloc[0]
    insights.append(f"💳 '{top_pm['payment_mode']}' used most: {top_pm['percentage']}% of transactions.")

    print("\n" + "="*50)
    print("           AUTO-GENERATED INSIGHTS")
    print("="*50)
    for ins in insights:
        print(" ", ins)
    print("="*50)

    return insights


# ─────────────────────────────────────────────
# CHARTS
# ─────────────────────────────────────────────

def _save_fig(name):
    path = os.path.join(PLOT_DIR, name)
    plt.tight_layout()
    plt.savefig(path, dpi=120, bbox_inches='tight')
    plt.close()
    print(f"  Chart saved: {path}")


def plot_monthly_bar(monthly):
    fig, ax = plt.subplots(figsize=(10, 5))
    x = np.arange(len(monthly))
    w = 0.35
    ax.bar(x - w/2, monthly['income'],  w, label='Income',  color='#16A34A', alpha=0.85)
    ax.bar(x + w/2, monthly['expense'], w, label='Expense', color='#DC2626', alpha=0.85)
    ax.set_xticks(x)
    ax.set_xticklabels(monthly['month_name'], fontsize=10)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v,_: f'₹{v/1000:.0f}K'))
    ax.set_title('Monthly Income vs Expense', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    _save_fig('monthly_income_expense.png')


def plot_category_pie(cat):
    fig, ax = plt.subplots(figsize=(8, 8))
    wedges, texts, autotexts = ax.pie(
        cat['total'], labels=cat['category_name'],
        autopct='%1.1f%%', colors=COLORS[:len(cat)],
        startangle=140, pctdistance=0.82
    )
    for at in autotexts:
        at.set_fontsize(8)
    ax.set_title('Category-wise Expense Distribution', fontsize=14, fontweight='bold')
    _save_fig('category_pie.png')


def plot_daily_line(daily):
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(daily['expense_date'], daily['daily_total'],
            color='#2563EB', linewidth=1.2, alpha=0.6, label='Daily')
    ax.plot(daily['expense_date'], daily['7day_avg'],
            color='#EA580C', linewidth=2.0, label='7-day Avg')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v,_: f'₹{v:,.0f}'))
    ax.set_title('Daily Spending Trend', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(alpha=0.3)
    fig.autofmt_xdate()
    _save_fig('daily_trend.png')


def plot_payment_donut(pm):
    fig, ax = plt.subplots(figsize=(7, 7))
    wedges, texts, autotexts = ax.pie(
        pm['total'], labels=pm['payment_mode'],
        autopct='%1.1f%%', colors=COLORS[:len(pm)],
        startangle=90, wedgeprops=dict(width=0.5)
    )
    ax.set_title('Payment Mode Distribution', fontsize=14, fontweight='bold')
    _save_fig('payment_donut.png')


def plot_budget_vs_actual(user_id=1):
    conn = get_connection()
    if not conn:
        return
    try:
        df = pd.read_sql(
            """SELECT b.month, b.amount AS budget,
                      COALESCE(SUM(e.amount),0) AS actual
               FROM budget b
               LEFT JOIN expenses e
                 ON b.user_id=e.user_id
                 AND b.month=MONTH(e.expense_date)
                 AND b.year=YEAR(e.expense_date)
               WHERE b.user_id=%s
               GROUP BY b.month, b.amount
               ORDER BY b.month""",
            conn, params=(user_id,)
        )
    finally:
        close_connection(conn)

    months = [str(m) for m in df['month']]
    x = np.arange(len(months))
    w = 0.35
    fig, ax = plt.subplots(figsize=(10, 5))
    b1 = ax.bar(x - w/2, df['budget'], w, label='Budget',  color='#2563EB', alpha=0.85)
    b2 = ax.bar(x + w/2, df['actual'], w, label='Actual',  color='#DC2626', alpha=0.85)
    ax.set_xticks(x)
    ax.set_xticklabels(months)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v,_: f'₹{v/1000:.0f}K'))
    ax.set_title('Budget vs Actual Expense', fontsize=14, fontweight='bold')
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    _save_fig('budget_vs_actual.png')


# ─────────────────────────────────────────────
# CSV EXPORT
# ─────────────────────────────────────────────

def export_to_csv(expenses_df, income_df):
    exp_path = os.path.join(EXPORT_DIR, 'expenses_export.csv')
    inc_path = os.path.join(EXPORT_DIR, 'income_export.csv')
    expenses_df.to_csv(exp_path, index=False)
    income_df.to_csv(inc_path,   index=False)
    print(f"\n✅ Exported:\n  {exp_path}\n  {inc_path}")


# ─────────────────────────────────────────────
# MAIN RUNNER
# ─────────────────────────────────────────────

def run_full_analysis(user_id=1):
    print("\n🔄 Loading data from database...")
    expenses_df, income_df = load_data(user_id)
    if expenses_df is None:
        return

    print(f"  Loaded {len(expenses_df)} expense records, {len(income_df)} income records.")

    stats   = summary_stats(expenses_df, income_df)
    monthly = monthly_analysis(expenses_df, income_df)
    cat     = category_analysis(expenses_df)
    daily   = daily_trend(expenses_df)
    pm      = payment_mode_analysis(expenses_df)

    generate_insights(expenses_df, income_df, stats)

    print("\n📊 Generating charts...")
    plot_monthly_bar(monthly)
    plot_category_pie(cat)
    plot_daily_line(daily)
    plot_payment_donut(pm)
    plot_budget_vs_actual(user_id)

    print("\n📁 Exporting CSV files...")
    export_to_csv(expenses_df, income_df)

    print("\n✅ Full analysis complete!")
    return stats


if __name__ == "__main__":
    run_full_analysis(user_id=1)
