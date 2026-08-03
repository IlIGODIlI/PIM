import sqlite3
from app.core.database import engine, Base
import app.main 

conn = sqlite3.connect('adn_db.db')
cursor = conn.cursor()

def try_drop(table):
    try:
        cursor.execute(f"DROP TABLE {table}")
        print(f"Dropped {table}")
    except Exception as e:
        print(f"Failed to drop {table}: {e}")

try_drop("gate_passes")
try_drop("packing_notes")
try_drop("convoy_notes")
conn.commit()
conn.close()

Base.metadata.create_all(bind=engine)
print("Recreated successfully")
