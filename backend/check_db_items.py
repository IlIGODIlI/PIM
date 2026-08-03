import sqlite3

conn = sqlite3.connect('adn_db.db')
cursor = conn.cursor()
cursor.execute("SELECT id, material_id, typeof(material_id) FROM demand_items;")
rows = cursor.fetchall()
for row in rows:
    print(f"Row: {row}")
conn.close()
