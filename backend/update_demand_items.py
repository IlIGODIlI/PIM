import sqlite3

conn = sqlite3.connect('adn_db.db')
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE demand_items ADD COLUMN condition VARCHAR DEFAULT 'Serviceable'")
    print("Added condition column to demand_items")
except Exception as e:
    print(f"Error: {e}")

conn.commit()
conn.close()
