import sqlite3

conn = sqlite3.connect('adn_db.db')
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE demand_items ADD COLUMN precedence VARCHAR")
    cursor.execute("ALTER TABLE demand_items ADD COLUMN type_of_issue VARCHAR")
    cursor.execute("ALTER TABLE demand_items ADD COLUMN authority VARCHAR")
    print("Added new columns to demand_items")
except Exception as e:
    print(f"Error: {e}")

conn.commit()
conn.close()
