import sqlite3

conn = sqlite3.connect('adn_db.db')
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE receipts ADD COLUMN inspection_notes VARCHAR")
    print("Added inspection_notes to receipts")
except Exception as e:
    print(f"Error: {e}")

try:
    cursor.execute("UPDATE receipts SET status = 'Received' WHERE status = 'Pending Inspection'")
    print("Updated old receipts to Received")
except Exception as e:
    print(f"Error: {e}")

conn.commit()
conn.close()
