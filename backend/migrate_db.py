import sqlite3

def add_columns():
    try:
        conn = sqlite3.connect('adn_db.db')
        cursor = conn.cursor()
        
        # Demands table
        try:
            cursor.execute("ALTER TABLE demands ADD COLUMN precedence VARCHAR")
            cursor.execute("ALTER TABLE demands ADD COLUMN type_of_issue VARCHAR")
            cursor.execute("ALTER TABLE demands ADD COLUMN authority VARCHAR")
            print("Added columns to demands table")
        except Exception as e:
            print(f"Demands alter error: {e}")
            
        # Demand items table
        try:
            cursor.execute("ALTER TABLE demand_items ADD COLUMN part_no VARCHAR")
            print("Added part_no to demand_items table")
        except Exception as e:
            print(f"DemandItems alter error: {e}")
            
        # Packing notes table
        try:
            cursor.execute("ALTER TABLE packing_notes ADD COLUMN package_type VARCHAR")
            cursor.execute("ALTER TABLE packing_notes ADD COLUMN pkg_method VARCHAR")
            cursor.execute("ALTER TABLE packing_notes ADD COLUMN weight_kgs FLOAT")
            cursor.execute("ALTER TABLE packing_notes ADD COLUMN width_mtr FLOAT")
            cursor.execute("ALTER TABLE packing_notes ADD COLUMN height_mtr FLOAT")
            cursor.execute("ALTER TABLE packing_notes ADD COLUMN volume_mtr FLOAT")
            cursor.execute("ALTER TABLE packing_notes ADD COLUMN remarks VARCHAR")
            print("Added columns to packing_notes table")
        except Exception as e:
            print(f"PackingNotes alter error: {e}")
            
        conn.commit()
        conn.close()
        print("Schema update complete!")
    except Exception as e:
        print(f"Connection error: {e}")

if __name__ == "__main__":
    add_columns()
