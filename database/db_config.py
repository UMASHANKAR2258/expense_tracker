# database/db_config.py
# Database connection configuration

import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    'host':     'localhost',
    'user':     'root',
    'password': 'Root@12345',   # <-- change this
    'database': 'expense_tracker',
    'port':     3306
}

def get_connection():
    """Return a live MySQL connection, or None on failure."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        if conn.is_connected():
            return conn
    except Error as e:
        print(f"[DB Error] {e}")
    return None


def close_connection(conn, cursor=None):
    """Safely close cursor and connection."""
    try:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()
    except Error:
        pass


def test_connection():
    conn = get_connection()
    if conn:
        print("✅ Connected to MySQL successfully!")
        close_connection(conn)
    else:
        print("❌ Connection failed. Check DB_CONFIG settings.")


if __name__ == "__main__":
    test_connection()
