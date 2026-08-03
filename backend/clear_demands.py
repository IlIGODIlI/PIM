import sqlite3

conn = sqlite3.connect('adn_db.db')
cursor = conn.cursor()
cursor.execute("DELETE FROM demands;")
cursor.execute("DELETE FROM demand_items;")
conn.commit()
conn.close()
print("Wiped demands clean!")
