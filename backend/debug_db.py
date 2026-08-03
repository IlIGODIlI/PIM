import sqlite3

conn = sqlite3.connect('adn_db.db')
cursor = conn.cursor()
cursor.execute("SELECT * FROM demands ORDER BY rowid DESC LIMIT 1;")
row = cursor.fetchone()
if row:
    cursor.execute("PRAGMA table_info(demands);")
    cols = cursor.fetchall()
    for col, val in zip(cols, row):
        print(f"{col[1]} ({col[2]}): {val} (Type: {type(val)})")
else:
    print("No rows found")
