import sqlite3

# 1. Your 12 Destinations
destinations_data = [
    {"title": "Munnar", "description": "A beautiful hill station famous for tea plantations and cool climate.", "image": "munnar.jpg"},
    {"title": "Alleppey", "description": "Famous for its backwaters and houseboat cruises.", "image": "alleppey.jpg"},
    {"title": "Kochi", "description": "Historic port city known for Fort Kochi and Chinese fishing nets.", "image": "fishing.jpg"},
    {"title": "Wayanad", "description": "A lush green district filled with forests, waterfalls and wildlife.", "image": "wayanad.jpg"},
    {"title": "Thekkady", "description": "Home to Periyar Wildlife Sanctuary and spice plantations.", "image": "thekk.jpg"},
    {"title": "Kovalam", "description": "A famous beach destination known for lighthouse beach.", "image": "LHK.jpg"},
    {"title": "Varkala", "description": "Unique cliffside beach destination in Kerala.", "image": "cafe.jpg"},
    {"title": "Kumarakom", "description": "Beautiful backwater village on the banks of Vembanad Lake.", "image": "kumar.jpg"},
    {"title": "Thrissur", "description": "Cultural capital of Kerala famous for Thrissur Pooram festival.", "image": "thrissur.jpg"},
    {"title": "Bekal", "description": "Coastal destination known for Bekal Fort and beaches.", "image": "bekal.jpg"},
    {"title": "Vagamon", "description": "Peaceful hill station known for meadows and pine forests.", "image": "vagamon.jpg"},
    {"title": "Athirappilly", "description": "Home to the famous Athirappilly Waterfalls.", "image": "aleep5.jpg"}
]

def sync():
    conn = sqlite3.connect("tourism.db")
    cursor = conn.cursor()
    
    # --- 1. DESTINATIONS TABLE ---
    cursor.execute("DROP TABLE IF EXISTS destinations")
    cursor.execute("""
        CREATE TABLE destinations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            image TEXT
        )
    """)
    for d in destinations_data:
        cursor.execute("INSERT INTO destinations (title, description, image) VALUES (?, ?, ?)",
                       (d['title'], d['description'], d['image']))

    # --- 2. USERS TABLE ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            password TEXT NOT NULL
        )
    """)

    # --- 3. BOOKINGS TABLE (MATCHES YOUR app.py ROUTE) ---
    # We DROP it first to make sure the new columns (start_date, hotel_name, etc.) are added
    cursor.execute("DROP TABLE IF EXISTS bookings")
    cursor.execute("""
        CREATE TABLE bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            destination_name TEXT,
            hotel_name TEXT,        -- Needed for your route
            start_date TEXT,        -- Matches start_str in app.py
            end_date TEXT,          -- Matches end_str in app.py
            transaction_id TEXT,
            status TEXT,            -- Matches 'Pending'
            total_price INTEGER,    -- Matches your calculation
            booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)
    
    conn.commit()
    conn.close()
    print("Success! All tables are perfectly synced with your app.py code.")

if __name__ == "__main__":
    sync()