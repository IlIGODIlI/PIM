import sqlite3

try:
    conn = sqlite3.connect('adn_db.db')
    cursor = conn.cursor()
    cursor.execute("ALTER TABLE demands ADD COLUMN brigade VARCHAR;")
    conn.commit()
    print("Column 'brigade' added to demands table successfully.")
except sqlite3.OperationalError as e:
    print(f"OperationalError: {e}. The column might already exist.")
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close()
