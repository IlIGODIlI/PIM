import sqlite3

conn = sqlite3.connect('adn_db.db')
cursor = conn.cursor()
try:
    cursor.execute("ALTER TABLE demands ADD COLUMN control_officer_notes VARCHAR")
    print("Column added successfully!")
except Exception as e:
    print(f"Error: {e}")
conn.commit()
conn.close()
