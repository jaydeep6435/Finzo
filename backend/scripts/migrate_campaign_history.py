import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "banking_platform.db")

def migrate():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Try adding columns. Ignore if they already exist.
    columns_to_add = [
        ("original_channel", "VARCHAR(50)"),
        ("execution_channel", "VARCHAR(50)"),
        ("fallback_applied", "BOOLEAN DEFAULT 0"),
        ("fallback_reason", "TEXT")
    ]
    
    for col_name, col_type in columns_to_add:
        try:
            cursor.execute(f"ALTER TABLE campaign_history ADD COLUMN {col_name} {col_type}")
            print(f"Added column {col_name}")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e).lower():
                print(f"Column {col_name} already exists")
            else:
                print(f"Error adding {col_name}: {e}")
                
    conn.commit()
    conn.close()

if __name__ == "__main__":
    if os.path.exists(DB_PATH):
        migrate()
        print("Migration complete.")
    else:
        print(f"DB not found at {DB_PATH}")
