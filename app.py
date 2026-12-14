from flask import Flask, render_template,abort
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import csv
import io
from flask import Flask, render_template, request, redirect, url_for, session, abort, Response
import sqlite3

app = Flask(__name__)
app.secret_key = 'any_random_string_here'

# Add these routes to your main app.py
import sqlite3

@app.route('/logout')
def logout():
    # This clears all data (user_id, username, etc.) from the session
    session.clear() 
    return redirect(url_for('home'))

@app.route('/delete_booking/<int:booking_id>', methods=['GET', 'POST'])
def delete_booking(booking_id):
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    
    conn = sqlite3.connect("tourism.db")
    cursor = conn.cursor()
    try:
        # This removes the specific booking using its unique ID
        cursor.execute("DELETE FROM bookings WHERE id = ?", (booking_id,))
        conn.commit()
    except Exception as e:
        print(f"Error deleting booking: {e}")
    finally:
        conn.close()
    
    # Send the admin back to the bookings list
    return redirect(url_for('admin_bookings'))


@app.route('/hotel_booking/<dest_name>/<hotel_name>')
def hotel_booking(dest_name, hotel_name):
    # 1. THE LOGIN CHECK (The "Fresh Start" Guard)
    if 'user_id' not in session:
        # If no user_id is in session, redirect to login page
        return redirect(url_for('login'))

    # 2. Find the destination data to get the hotel price/details
    dest = next((d for d in destinations if d['title'].lower() == dest_name.lower()), None)
    
    # Safety check in case the destination isn't found
    if not dest:
        abort(404)

    # 3. Find the specific hotel within that destination
    hotel = next((h for h in dest['hotels'] if h['name'] == hotel_name), None)
    
    if not hotel:
        abort(404)
        
    return render_template('hotel_package.html', destination=dest, hotel=hotel)



# Change the top line to include methods=['GET', 'POST']
@app.route('/delete_user/<int:user_id>', methods=['GET', 'POST'])
def delete_user(user_id):
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    
    conn = sqlite3.connect("tourism.db")
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
    except Exception as e:
        print(f"Error deleting user: {e}")
    finally:
        conn.close()
    
    # After deleting, send the admin back to the user list
    return redirect(url_for('admin_users'))

def get_db_counts():
    conn = sqlite3.connect("tourism.db")
    cursor = conn.cursor()
    
    # 1. Count users from DB
    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]
    
    # 2. Count destinations from the LIST (not the DB)
    # This prevents the "no such table: destinations" error
    dest_count = len(destinations) 
    
    # 3. Count bookings from DB
    # We use TRY/EXCEPT here just in case the bookings table is also missing
    try:
        cursor.execute("SELECT COUNT(*) FROM bookings")
        booking_count = cursor.fetchone()[0]
    except sqlite3.OperationalError:
        booking_count = 0
    
    conn.close()
    return user_count, dest_count, booking_count

@app.route('/about')
def about():
    return render_template('about.html')

destinations = [

# MUNNAR
{
"title":"Munnar",
"description":"A beautiful hill station famous for tea plantations and cool climate.",
"specialty": "Munnar is a famous hill station in Kerala known for its vast tea plantations 🍃 and cool climate ❄️, "
"making it a perfect escape from heat. It is located at the confluence of three rivers 🏞️—Mudrapuzha, "
"Nallathanni, and Kundala. The region is covered with misty mountains ⛰️ and lush green valleys 🌿, "
"creating breathtaking scenery. One of the main attractions is Eravikulam National Park 🐐, which is home to the rare Nilgiri Tahr 🐾. "
"Munnar is also known for its beautiful waterfalls 💦, winding roads 🚗, and tea museums ☕ that showcase the history of tea production. "
"Tourists can enjoy trekking 🥾, nature walks 🚶‍♂️, and photography 📸. The peaceful environment 😌 and"
" refreshing air make Munnar one of the most popular tourist destinations ⭐ in KeralaWander through the emerald-green tea estates where the mist kisses "
"the mountains, and discover the rare Neelakurinji flowers that transform the hills into a purple paradise every twelve years.",
"image":"munnar.jpg",

"hotels":[
{"name":"Tea Valley Resort","image":"munnar_hotel1.jpg","price":"3200","description":"Resort with scenic tea garden views."},

{"name":"Windermere Estate","image":"munnar_hotel2.jpg","price":"4500","description":"Luxury plantation stay in the hills."},

{"name":"Chandys Windy Woods","image":"munnar_hotel3.jpg","price":"5100","description":"Premium resort with infinity pool."}
]
},

# ALLEPPEY
{
"title":"Alleppey",
"description":"Famous for its backwaters and houseboat cruises.",
"specialty": " Alleppey is a famous backwater destination known for its houseboat cruises 🚤 and beautiful canals 🌊. "
"It is popularly called the “Venice of the East” due to its network of waterways. "
"The region is surrounded by coconut trees 🌴 and lush greenery 🌿. "
"Visitors can experience traditional village life 🏡 while cruising through the backwaters."
" The houseboats 🛏️ provide comfortable stays with authentic Kerala food 🍛. "
"Alleppey is also known for its snake boat races 🚣 held during festivals. The calm waters and scenic beauty create a peaceful atmosphere 😌."
" It is an ideal place for relaxation and photography 📸. Tourists enjoy sunrise 🌅 and sunset views 🌇 over the backwaters."
" The destination attracts visitors from all over the world 🌍. It is one of the top tourist attractions ⭐ in Kerala."
"Drift along the palm-fringed backwaters in a traditional luxury houseboat, witnessing the rhythmic life of the 'Venice of the East' and "
"the legendary excitement of the Nehru Trophy Snake Boat Races.",
"image":"alleppey.jpg",

"hotels":[
{"name":"Punnamada Resort","image":"alleppey_hotel1.jpg","price":"4200","description":"Backwater resort with traditional Kerala design."},

{"name":"Lake Palace Resort","image":"alleppey_hotel2.jpg","price":"3800","description":"Beautiful lakefront luxury resort."},

{"name":"Ramada Alleppey","image":"alleppey_hotel3.jpg","price":"4600","description":"Modern hotel with lake view rooms."}
]
},

# KOCHI
{
"title":"Kochi",
"description":"Historic port city known for Fort Kochi and Chinese fishing nets.",
"specialty":"Kochi is a major port city known for its rich history 🏛️ and cultural diversity 🎭. "
"It has been influenced by Portuguese, Dutch, and British rule 🌍. The city is famous for the Chinese fishing nets 🎣,"
" which are unique to this region. The Fort Kochi area 🏝️ showcases colonial architecture and heritage buildings."
" Kochi also has churches ⛪, temples 🛕, and mosques 🕌 reflecting unity in diversity. "
"Visitors can explore art galleries 🖼️ and museums. It is also known for its shopping markets 🛍️ and spices 🌶️. "
"The city offers delicious seafood 🦐 and local cuisine. Kochi hosts cultural events like the Kochi-Muziris Biennale 🎨. "
"It is a blend of modern city life 🌆 and tradition. Kochi is one of the most vibrant tourist destinations ⭐ in Kerala."
"Step into a living museum where history breathes through the iconic Chinese Fishing Nets and the colonial charm of Fort Kochi."
" Wander through the fragrant Spice Market and the historic Jewish Synagogue, where every cobblestone tells a story of ancient maritime trade and cultural fusion.",
"image":"fishing.jpg",

"hotels":[
{"name":"Brunton Boatyard","image":"kochi_hotel1.jpg","price":"6200","description":"Heritage luxury hotel in Fort Kochi."},

{"name":"Trident Kochi","image":"kochi_hotel2.jpg","price":"5400","description":"Elegant waterfront luxury hotel."},

{"name":"Fragrant Nature Kochi","image":"kochi_hotel3.jpg","price":"5800","description":"Luxury boutique hotel with heritage design."}
]
},

# WAYANAD
{
"title":"Wayanad",
"description":"A lush green district filled with forests, waterfalls and wildlife.",
"specialty":" Wayanad is a beautiful hill district known for its dense forests 🌳, wildlife 🐘, and natural beauty 🌄. "
"It is located in the Western Ghats and is famous for its cool climate ❄️ and rich biodiversity 🌿. "
"One of the major attractions is the Edakkal Caves 🪨, which contain ancient carvings ✍️ from prehistoric times. "
"Wayanad is also known for its stunning waterfalls 💦, such as Soochipara and Meenmutty, and spice plantations 🌶️. "
"The Wayanad Wildlife Sanctuary 🐾 is home to elephants, deer, and many bird species 🦜. "
"Visitors can enjoy trekking 🥾, camping ⛺, and exploring nature trails 🚶‍♂️. "
"The calm and refreshing atmosphere 😌 makes Wayanad a perfect destination for nature lovers ⭐ and adventure seekers."
"Deep within the Western Ghats, discover a prehistoric sanctuary where the mysterious Edakkal Caves whisper secrets of the Neolithic age. "
"Trek through lush rainforests to hidden waterfalls and sprawling spice plantations that make this 'Land of Paddy Fields' a true wilderness retreat.",
"image":"wayanad.jpg",

"hotels":[
{"name":"Vythiri Village Resort","image":"wayanad_hotel1.jpg","price":"4300","description":"Eco luxury resort surrounded by forest."},

{"name":"Windflower Resort","image":"wayanad_hotel2.jpg","price":"4700","description":"Peaceful resort with valley views."},

{"name":"Banasura Hill Resort","image":"wayanad_hotel3.jpg","price":"4100","description":"Eco-friendly resort made of mud architecture."}
]
},

# THEKKADY
{
"title":"Thekkady",
"description":"Home to Periyar Wildlife Sanctuary and spice plantations.",
"specialty":"Thekkady is a popular destination for wildlife and nature lovers 🐘, located in the Western Ghats ⛰️. "
"It is home to the famous Periyar Wildlife Sanctuary 🌳, where visitors can spot elephants 🐘, deer 🦌, and many bird species 🦜. "
"Boat rides 🚤 on Periyar Lake offer a unique wildlife experience 🐾. Thekkady is also known for its spice plantations 🌶️ and guided tours 🚶‍♂️. "
"Activities like trekking 🥾 and bamboo rafting 🛶 add adventure to the trip. The fresh air 🌿 and peaceful surroundings 😌 make "
"Thekkady a perfect blend of adventure and relaxation ⭐.Immerse yourself in the wild heart of Kerala at the Periyar Tiger Reserve, "
"where you can sail across a serene lake while elephants roam the shores. The air here is heavy with the scent of fresh cardamom and cinnamon, "
"drifting from the world-famous spice plantations that carpet the hills.",
"image":"thekk.jpg",

"hotels":[
{"name":"Spice Village Resort","image":"thekkady_hotel1.jpg","price":"4800","description":"Eco resort inspired by tribal huts."},

{"name":"Greenwoods Resort","image":"thekkady_hotel2.jpg","price":"4200","description":"Nature resort close to Periyar forest."},

{"name":"Cardamom County","image":"thekkady_hotel3.jpg","price":"4400","description":"Luxury forest retreat."}
]
},

# KOVALAM
{
"title":"Kovalam",
"description":"A famous beach destination known for lighthouse beach.",
"specialty":"Kovalam is one of Kerala’s most famous beach destinations 🏖️, known for its crescent-shaped coastline 🌊 and lively vibe 🎉. "
"The popular Lighthouse Beach 🗼 offers panoramic views of the sea 🌅 and is ideal for swimming and sunbathing 🌞. "
"Visitors can enjoy water sports like surfing 🏄‍♂️ and relax at beachside cafes 🏨. Kovalam is also known for Ayurvedic treatments 🌿 and "
"wellness experiences. The golden sands ✨, soothing waves 🌊, and vibrant atmosphere make it a perfect destination for "
"both relaxation and fun ⭐.Experience the quintessential beach paradise at Kovalam’s famous crescent-shaped shores. "
"From the iconic red-and-white striped lighthouse that guards the Vizhinjam coast to the rejuvenating Ayurvedic retreats by the Arabian Sea, "
"it is the perfect sanctuary for sun-seekers and soul-searchers alike.",
"image":"LHK.jpg",

"hotels":[
{"name":"Taj Green Cove","image":"kovalam_hotel1.jpg","price":"7200","description":"Luxury beachside Taj resort."},

{"name":"Uday Samudra Beach Resort","image":"kovalam_hotel2.jpg","price":"5400","description":"Beachfront resort with multiple pools."},

{"name":"The Leela Kovalam","image":"kovalam_hotel3.jpg","price":"8200","description":"Cliff top luxury beach resort."}
]
},

# VARKALA
{
"title":"Varkala",
"description":"Unique cliffside beach destination in Kerala.",
"specialty":"Varkala is a unique coastal destination known for its stunning cliffs 🌄 overlooking the Arabian Sea 🌊. "
"The famous Varkala Cliff is lined with cafes ☕, shops 🛍️, and yoga centers 🧘‍♀️, offering breathtaking sunset views 🌅. "
"The nearby beach 🏖️ is clean and peaceful, ideal for swimming and relaxation 🌞. Varkala is also a spiritual destination with the "
"Janardanaswamy Temple 🛕 attracting devotees. The calm atmosphere 😌 and scenic beauty 🌿 make it perfect for unwinding. "
"It offers a blend of nature, spirituality, and leisure ⭐.Marvel at the dramatic sight of towering red cliffs that stand sentinel over "
"the Papanasam Beach, where natural mineral springs are said to wash away sins. This unique geological wonder "
"offers world-class sunsets and a bohemian spirit that makes it unlike any other coastal destination in India",
"image":"cafe.jpg",

"hotels":[
{"name":"Gateway Varkala","image":"varkala_hotel1.jpg","price":"4300","description":"Cliffside hotel with sea views."},

{"name":"B'Canti Boutique Resort","image":"varkala_hotel2.jpg","price":"3900","description":"Boutique stay near the beach."},

{"name":"Palm Tree Heritage","image":"varkala_hotel3.jpg","price":"3200","description":"Budget friendly beach stay."}
]
},

# KUMARAKOM
{
"title":"Kumarakom",
"description":"Beautiful backwater village on the banks of Vembanad Lake.",
"specialty":"Kumarakom is a serene backwater destination known for its calm waters 🌊 and lush greenery 🌿."
" Located near Vembanad Lake 🚤, it offers beautiful houseboat experiences 🛶 where visitors can relax and enjoy scenic views 🌅. "
"The region is also famous for the Kumarakom Bird Sanctuary 🐦, home to many migratory birds 🦜. Surrounded by coconut trees 🌴, "
"it is perfect for a peaceful getaway 😌. Activities like fishing 🎣 and village walks 🚶‍♂️ add to the charm. "
"The slow pace of life and natural beauty make Kumarakom a perfect retreat for relaxation and nature lovers ⭐."
"Surrender to the slow rhythm of the backwaters on the banks of the vast Vembanad Lake. "
"Known for its world-renowned Bird Sanctuary and luxury lakeside resorts, Kumarakom is a lush emerald paradise where the water, "
"the sky, and the lilies meet in perfect harmony.",
"image":"kumar.jpg",

"hotels":[
{"name":"Kumarakom Lake Resort","image":"kumarakom_hotel1.jpg","price":"8500","description":"Luxury heritage backwater resort."},

{"name":"Taj Kumarakom Resort","image":"kumarakom_hotel2.jpg","price":"7600","description":"Premium lakeside Taj property."},

{"name":"Coconut Lagoon","image":"kumarakom_hotel3.jpg","price":"6900","description":"Eco luxury resort in backwaters."}
]
},

# THRISSUR
{
"title":"Thrissur",
"description":"Cultural capital of Kerala famous for Thrissur Pooram festival.",
"specialty":"Thrissur is known as the cultural heart of Kerala 🎭, rich in traditions, "
"temples, and festivals 🐘. The city is famous for the grand Thrissur Pooram 🎆, "
"featuring decorated elephants and spectacular fireworks 🎇. It is also home to the historic Vadakkunnathan Temple 🛕, "
"known for its architecture and spiritual significance. Thrissur has a vibrant cultural scene with art, music, and dance 🎶. "
"Visitors can explore parks 🌳, museums 🏛️, and local markets 🛍️. The lively atmosphere and rich heritage make"
" Thrissur a must-visit destination to experience Kerala’s traditions and culture ⭐."
"Witness the grand spectacle of the 'Cultural Capital of Kerala,' where the magnificent Vadakkunnathan Temple "
"stands as a testament to ancient architecture. It is a land of vibrant festivals, sacred elephants, "
"and the legendary Thrissur Pooram, the most colorful celebration in the state.",
"image":"thrissur.jpg",

"hotels":[
{"name":"Joys Palace","image":"thirssur_hotel1.jpg","price":"3500","description":"Comfortable city hotel."},

{"name":"Hyatt Regency Thrissur","image":"thirssur_hotel2.jpg","price":"5800","description":"Luxury international hotel."},

{"name":"Dass Continental","image":"thirssur_hotel3.jpg","price":"3200","description":"Popular business hotel."}
]
},

# BEKAL
{
"title":"Bekal",
"description":"Coastal destination known for Bekal Fort and beaches.",
"specialty":"Bekal is a scenic coastal destination known for its historic charm 🏰 and serene beaches 🏖️. "
"Located along the Arabian Sea 🌊, it is famous for the majestic Bekal Fort, which offers stunning sea views 🌅. "
"The fort is one of the largest in Kerala and is perfect for photography 📸 and sightseeing. "
"Bekal Beach provides a calm and peaceful environment for walks 🚶‍♀️ and relaxation. "
"The combination of history and natural beauty makes it unique 🌿. The cool sea breeze 🌊 and beautiful sunsets 🌅 create a "
"refreshing experience for visitors seeking peace and scenic beauty ⭐.Explore the majestic keyhole-shaped Bekal Fort,"
" the largest and best-preserved fortress in Kerala, standing tall against the crashing waves of the Arabian Sea. "
"With its sprawling walkways and golden beaches, Bekal offers a regal escape into the state’s heroic past and coastal beauty.",
"image":"bekal.jpg",

"hotels":[
{"name":"Taj Bekal Resort","image":"bekal_hotel1.jpg","price":"8700","description":"Luxury beach resort by Taj."},

{"name":"Lalit Resort Bekal","image":"bekal_hotel2.jpg","price":"8200","description":"Large beachfront luxury resort."},

{"name":"Bekal Fort Heritage","image":"bekal_hotel3.jpg","price":"4100","description":"Comfortable stay near Bekal Fort."}
]
},

# VAGAMON
{
"title":"Vagamon",
"description":"Peaceful hill station known for meadows and pine forests.",
"specialty":"Vagamon is a peaceful hill station known for its rolling meadows 🌄, pine forests 🌲, "
"and cool climate ❄️. Located in the Western Ghats ⛰️, it offers breathtaking views of misty valleys and lush greenery 🌿."
" The region is perfect for nature lovers, with scenic viewpoints and quiet surroundings 🍃. "
"Visitors can explore pine forests, enjoy trekking 🥾, and experience paragliding 🪂 over the hills. "
"The tea plantations add to its charm, while camping ⛺ and nature walks 🚶‍♂️ make the visit more exciting."
" The calm and refreshing atmosphere 😌 makes Vagamon an ideal destination for relaxation and adventure ⭐."
"Escape to the misty 'Scotland of Asia,' where rolling green meadows, pine forests, and orchid gardens create a dreamlike landscape."
" Whether you are paragliding over the velvet hills or seeking solitude in the Kurisumala ashram,"
" Vagamon is a breath of fresh, cool mountain air.",
"image":"vagamon.jpg",

"hotels":[
{"name":"Vagamon Heights Resort","image":"vagamon_hotel1.jpg","price":"3400","description":"Resort with beautiful valley views."},

{"name":"Winter Vale Green Stay","image":"vagamon_hotel2.jpg","price":"2900","description":"Budget eco stay in hills."},

{"name":"Vanilla County","image":"vagamon_hotel3.jpg","price":"3600","description":"Plantation stay experience."}
]
},

# ATHIRAPPILLY
{
"title":"Athirappilly",
"description":"Home to the famous Athirappilly Waterfalls.",
"specialty":"Athirappilly Waterfalls is one of the most beautiful and famous waterfalls in Kerala 🌿, "
"often called the “Niagara of India” 💧. It is located on the Chalakudy River and falls from a height of about 80 feet, "
"creating a wide and powerful cascade 🌊. Surrounded by dense green forests 🌳 and rich wildlife, "
"the place offers a calm and refreshing atmosphere 😌. It is especially stunning during the monsoon season 🌧️ when the water flow is at its peak. "
"Athirappilly is also a popular tourist and film location 🎬, featured in movies like Baahubali: The Beginning. "
"Visitors can enjoy nature walks 🚶‍♂️, photography 📸, and explore nearby attractions, making it a must-visit destination in Kerala ⭐"
"Stand in awe before the 'Niagara of India,' where the Chalakudy River plunges 80 feet down in a thunderous roar. "
"Surrounded by dense Sholayar forests and rare wildlife, these majestic waterfalls offer a raw, "
"powerful encounter with nature’s untamed beauty.",
"image":"aleep5.jpg",

"hotels":[
{"name":"Rainforest Resort","image":"athirappilly_hotel1.jpg","price":"6200","description":"Resort facing the waterfall."},

{"name":"Casa Rio Resort","image":"athirappilly_hotel2.jpg","price":"4300","description":"Nature resort near waterfalls."},

{"name":"Athirappilly Green Trees","image":"athirappilly_hotel3.jpg","price":"3100","description":"Peaceful stay in forest surroundings."}
]
}

]

@app.route('/')
def home():
    conn = sqlite3.connect("tourism.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    # Fetching just the basic info
    cursor.execute("SELECT * FROM destinations")
    destinations = cursor.fetchall()
    conn.close()
    return render_template('index.html', destinations=destinations)

@app.route('/admin/report')
def generate_report():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    
    conn = sqlite3.connect("tourism.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # 1. Fetch the bookings
    cursor.execute("""
        SELECT b.*, u.username 
        FROM bookings b 
        JOIN users u ON b.user_id = u.id
    """)
    rows = cursor.fetchall()
    
    total_bookings = len(rows)
    total_revenue = 0
    report_rows = [] 

    # 2. CALCULATE THE PRICE FOR EACH ROW
    for row in rows:
        row_data = dict(row) # Convert to dictionary so we can add the price
        
        # Find the destination price from your destinations list
        dest = next((d for d in destinations if d['title'] == row['destination_name']), None)
        price_per_night = 0
        if dest:
            hotel = next((h for h in dest['hotels'] if h['name'] == row['hotel_name']), None)
            if hotel:
                price_per_night = int(hotel['price'])
        
        # Calculate how many days they stayed
        try:
            start = datetime.strptime(row['start_date'], '%Y-%m-%d')
            end = datetime.strptime(row['end_date'], '%Y-%m-%d')
            days = (end - start).days
            if days <= 0: days = 1 # Minimum 1 day charge
        except:
            days = 1 # Fallback if dates are messy
        
        # Calculate revenue for this specific row
        booking_revenue = days * price_per_night
        total_revenue += booking_revenue
        
        # THIS IS THE KEY: We add the calculated price to the row data
        row_data['booking_revenue'] = "{:,.2f}".format(booking_revenue)
        report_rows.append(row_data)

    conn.close()

    # 3. Send the NEW report_rows list to the template
    return render_template('report.html', 
                           rows=report_rows, 
                           total_bookings=total_bookings, 
                           total_revenue=total_revenue,
                           date=datetime.now().strftime('%B %d, %Y'))


@app.route('/destination/<name>')
def destination_page(name):
    dest = next((d for d in destinations if d['title'].lower() == name.lower()), None)
    if not dest: abort(404)
    return render_template('destination.html', destination=dest)

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        user = request.form.get('username')
        pwd = request.form.get('password')
        # Simple check for now - you can add DB check later
        if user == 'admin' and pwd == 'admin123':
            session['admin'] = user
            return redirect(url_for('admin_dashboard'))
    return render_template('admin_login.html')

@app.route('/admin_dashboard')
def admin_dashboard():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    
    # Get the real counts from the database
    u, d, b = get_db_counts() 
    
    return render_template('admin_dashboard.html', 
                           total_users=u, 
                           total_destinations=d, 
                           total_bookings=b)


# --- ADMIN MANAGEMENT ROUTES ---

@app.route('/admin_destination')
def admin_destinations():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    
    conn = sqlite3.connect("tourism.db")
    conn.row_factory = sqlite3.Row # This allows us to access columns by name
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM destinations")
    all_destinations = cursor.fetchall()
    conn.close()
    
    return render_template('admin_destination.html', destinations=all_destinations)

@app.route('/admin_users')
def admin_users():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    
    conn = sqlite3.connect("tourism.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    try:
        # Use * to fetch everything so we don't crash on specific column names
        cursor.execute("SELECT * FROM users") 
        all_users = cursor.fetchall()
        conn.close()
        return render_template('admin_users.html', users=all_users)
    except Exception as e:
        conn.close()
        return f"Database Error: {e}"
    

@app.route('/admin_bookings')
def admin_bookings():
    if 'admin' not in session:
        return redirect(url_for('admin_login'))
    
    conn = sqlite3.connect("tourism.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # This JOIN links the user_id in bookings to the id in users
    cursor.execute("""
        SELECT bookings.*, users.username 
        FROM bookings 
        JOIN users ON bookings.user_id = users.id
    """)
    all_bookings = cursor.fetchall()
    conn.close()
    
    return render_template('admin_bookings.html', bookings=all_bookings)


@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect(url_for('home'))
    

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        conn = sqlite3.connect("tourism.db")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        conn.close()

        # FIX: Added check_password_hash to handle the scrambled password
        if user and check_password_hash(user['password'], password): 
            session['user_id'] = user['id']
            session['username'] = user['username'] # Matches 'username' in DB
            return redirect(url_for('home'))
        else:
            return "Invalid email or password. <a href='/login'>Try again</a>"

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        phone = request.form.get('phone')
        # Use a real password hash for security
        password = generate_password_hash(request.form.get('password'))

        conn = sqlite3.connect("tourism.db")
        cursor = conn.cursor()
        try:
            # FIX: Changed 'name' to 'username' to match your init_db.py
            cursor.execute("INSERT INTO users (username, email, phone, password) VALUES (?, ?, ?, ?)", 
                           (username, email, phone, password))
            conn.commit()
            return redirect(url_for('login'))
        except Exception as e:
            return f"Error: {e}"
        finally:
            conn.close()
            
    return render_template('register.html')

@app.route('/book/<dest_name>', methods=['POST'])
def book_destination(dest_name):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # 1. Get form data
    hotel_name = request.form.get('hotel_name')
    start_str = request.form.get('start_date')
    end_str = request.form.get('end_date')
    trans_id = request.form.get('transaction_id')
    
    # 2. Calculate Stay Duration
    start_date = datetime.strptime(start_str, '%Y-%m-%d')
    end_date = datetime.strptime(end_str, '%Y-%m-%d')
    duration = (end_date - start_date).days
    
    if duration <= 0:
        return "Error: Check-out date must be after check-in date", 400

    # 3. DYNAMIC PRICE CALCULATION (For each specific hotel)
    # First, find the right destination in your list
    dest = next((d for d in destinations if d['title'].lower() == dest_name.lower()), None)
    
    price_per_night = 0
    if dest:
        # Second, find the specific hotel inside that destination
        hotel = next((h for h in dest['hotels'] if h['name'] == hotel_name), None)
        if hotel:
            # IMPORTANT: Convert "2900" (string) to 2900 (integer)
            price_per_night = int(hotel.get('price', 0))

    total_price = duration * price_per_night

    # 4. Save to Database (Ensure total_price is included)
    conn = sqlite3.connect("tourism.db")
    cursor = conn.cursor()
    # If your table doesn't have a total_price column yet, we'll just pass it to the success page
    cursor.execute("""
        INSERT INTO bookings (user_id, destination_name, hotel_name, start_date, end_date, transaction_id, status) 
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (session['user_id'], dest_name, hotel_name, start_str, end_str, trans_id, 'Pending'))
    conn.commit()
    conn.close()
    
    return render_template('booking_success.html', 
                           user=session.get('username'), 
                           location=dest_name, 
                           hotel=hotel_name,
                           days=duration,
                           total=total_price,
                           transaction_id=trans_id)
    
if __name__ == '__main__':
    app.run(debug=True, port=5000)