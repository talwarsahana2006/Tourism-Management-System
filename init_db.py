import sqlite3

def init_db():
    conn = sqlite3.connect("tourism.db")
    cursor = conn.cursor()
    

    cursor.execute('''
    CREATE TABLE bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        destination_name TEXT,
        hotel_name TEXT,
        start_date TEXT,
        end_date TEXT,
        transaction_id TEXT,  -- Added this!
        status TEXT,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
''')
    
    # Create the users table with all the columns we need
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            password TEXT NOT NULL
        )
    ''')
    

     # Create the destinations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS destinations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT
        )
    ''')
    
    # Create the bookings table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        destination_name TEXT,
        hotel_name TEXT,
        start_date TEXT,   -- New Column
        end_date TEXT,     -- New Column
        status TEXT,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
''')
    

    # Add this to your bookings table creation script
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        destination_name TEXT,
        hotel_name TEXT,
        start_date TEXT,
        end_date TEXT,
        transaction_id TEXT,  -- New Column
        status TEXT,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
''')
    
    conn.commit()
    conn.close()
    print("Database and tables created successfully!")

if __name__ == "__main__":
    init_db()