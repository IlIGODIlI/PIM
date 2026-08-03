import sqlite3

try:
    conn = sqlite3.connect('adn_db.db')
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(demands);")
    columns = cursor.fetchall()
    print("Columns in 'demands' table:")
    for col in columns:
        print(col[1])
except Exception as e:
    print(f"Error: {e}")
