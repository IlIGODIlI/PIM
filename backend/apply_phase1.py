import sqlite3
from app.core.database import engine, Base
import app.main

conn = sqlite3.connect('adn_db.db')
cursor = conn.cursor()

def drop(t):
    try:
        cursor.execute(f"DROP TABLE {t}")
        print(f"Dropped {t}")
    except:
        pass

drop("document_sequences")
drop("scale_master")
drop("materials")
drop("depots")
drop("warehouses")
drop("bins")
drop("bin_cards")
drop("nacs")
drop("stock_ledger")

conn.commit()
conn.close()

Base.metadata.create_all(bind=engine)
print("Phase 1 DB schema successfully applied")
