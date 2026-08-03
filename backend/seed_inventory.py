import sqlite3
import uuid

# Define 10 fixed UUIDs for the items so they can be easily matched in the frontend
inventory = [
    ("a0000000-0000-0000-0000-000000000001", "MTRL-01", "Boots, Combat", "Prs", "Life Cycle Clothing", "A", "Clothing", "All", "AHQ Order"),
    ("a0000000-0000-0000-0000-000000000002", "MTRL-02", "Combat Dress", "Nos", "Life Cycle Clothing", "A", "Clothing", "All", "AHQ Order"),
    ("a0000000-0000-0000-0000-000000000003", "MTRL-03", "Sleeping Bag", "Nos", "Life Cycle Clothing", "A", "General", "All", "Initial Scaling"),
    ("a0000000-0000-0000-0000-000000000004", "MTRL-04", "Rucksack", "Nos", "Life Cycle Clothing", "A", "General", "All", "Initial Scaling"),
    ("a0000000-0000-0000-0000-000000000005", "MTRL-05", "Helmet, Ballistic", "Nos", "Unit Local Purchase", "B", "Armor", "Combat", "Command Release Order"),
    ("a0000000-0000-0000-0000-000000000006", "MTRL-06", "Jacket, Extreme Cold Weather", "Nos", "Life Cycle Clothing", "A", "Clothing", "High Alt", "AHQ Order"),
    ("a0000000-0000-0000-0000-000000000007", "MTRL-07", "Gloves, Woolen", "Prs", "Life Cycle Clothing", "A", "Clothing", "All", "AHQ Order"),
    ("a0000000-0000-0000-0000-000000000008", "MTRL-08", "Socks, Worsted", "Prs", "Life Cycle Clothing", "A", "Clothing", "All", "AHQ Order"),
    ("a0000000-0000-0000-0000-000000000009", "MTRL-09", "Belt, Web", "Nos", "Life Cycle Clothing", "A", "Clothing", "All", "Initial Scaling"),
    ("a0000000-0000-0000-0000-000000000010", "MTRL-10", "Cap, FS", "Nos", "Life Cycle Clothing", "A", "Clothing", "All", "Initial Scaling"),
]

def seed():
    conn = sqlite3.connect('adn_db.db')
    cursor = conn.cursor()
    
    for item in inventory:
        id_bytes = uuid.UUID(item[0]).bytes
        # Wait, SQLAlchemy UUID stores it as a 32 char hex string in SQLite (since SQLite has no native UUID).
        # Let's check how SQLAlchemy stores it: typically as a 32-character hex string without hyphens, or a 36-character string.
        # It's safest to store it as a 32-character hex string for SQLAlchemy in SQLite.
        uuid_str = item[0].replace('-', '')
        
        # Check if exists
        cursor.execute("SELECT id FROM materials WHERE part_no = ?", (item[1],))
        if cursor.fetchone():
            print(f"Skipping {item[1]}, already exists.")
            continue
            
        cursor.execute('''
            INSERT INTO materials (id, part_no, nomenclature, unit_of_measure, stock_head, category, section, applicability, default_authority)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (uuid_str, item[1], item[2], item[3], item[4], item[5], item[6], item[7], item[8]))
    
    conn.commit()
    print("Successfully seeded 10 inventory items.")
    conn.close()

if __name__ == '__main__':
    seed()
