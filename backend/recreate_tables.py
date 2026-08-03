import sqlite3
import app.main
from app.core.database import engine, Base

conn = sqlite3.connect('adn_db.db')
cursor = conn.cursor()
try:
    cursor.execute("DROP TABLE packing_notes")
    cursor.execute("DROP TABLE gate_passes")
except Exception as e:
    pass
conn.commit()
conn.close()

# Recreate them cleanly
Base.metadata.create_all(bind=engine)
print("Recreated tables successfully!")
