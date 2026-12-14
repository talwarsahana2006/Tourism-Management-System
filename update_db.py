import sqlite3

conn = sqlite3.connect("tourism.db")
cursor = conn.cursor()

try:
    # This command adds the missing column to your existing table
    cursor.execute("ALTER TABLE bookings ADD COLUMN transaction_id TEXT")
    conn.commit()
    print("Column added successfully!")
except sqlite3.OperationalError:
    print("Column already exists or table not found.")

conn.close()