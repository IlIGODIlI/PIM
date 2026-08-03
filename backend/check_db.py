import sqlite3

conn = sqlite3.connect('adn_db.db')
cursor = conn.cursor()
cursor.execute("SELECT id, demand_number, requesting_unit_id, typeof(requesting_unit_id) FROM demands;")
rows = cursor.fetchall()
for row in rows:
    print(f"Row: {row}")
conn.close()
