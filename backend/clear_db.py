import sqlite3

conn = sqlite3.connect('adn_db.db')
cursor = conn.cursor()
cursor.execute("DELETE FROM demands WHERE typeof(requesting_unit_id) = 'real';")
cursor.execute("DELETE FROM demand_items;")
conn.commit()
conn.close()
print("Cleaned up bad floats!")
