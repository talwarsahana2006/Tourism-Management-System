from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "ktm_secret_key_2026"

DB_NAME = "tourism.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    # Create Tables
    cursor.execute("CREATE TABLE IF NOT EXISTS admin (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT)")
    cursor.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, password TEXT)")
    cursor.execute("CREATE TABLE IF NOT EXISTS destinations (id INTEGER PRIMARY KEY, name TEXT, description TEXT, price TEXT, image TEXT)")
    cursor.execute("CREATE TABLE IF NOT EXISTS bookings (id INTEGER PRIMARY KEY, user_id INTEGER, destination_id INTEGER, date TEXT, status TEXT)")
    
    # Insert Default Admin if not exists
    cursor.execute("SELECT * FROM admin WHERE username=?", ("admin",))
    if not cursor.fetchone():
        hashed = generate_password_hash("admin123")
        cursor.execute("INSERT INTO admin (username, password) VALUES (?, ?)", ("admin", hashed))
    
    conn.commit()
    conn.close()

# --- BOOKINGS VIEW ---
@app.route("/admin_bookings")
def admin_bookings():
    if 'admin' not in session: return redirect(url_for('login'))
    conn = get_db()
    # Joining tables to show the User Name and Destination Name together
    query = """
        SELECT bookings.id, users.name as user_name, destinations.name as dest_name, bookings.date 
        FROM bookings
        JOIN users ON bookings.user_id = users.id
        JOIN destinations ON bookings.destination_id = destinations.id
    """
    items = conn.execute(query).fetchall()
    conn.close()
    return render_template("admin_bookings.html", bookings=items)

# --- ADD DESTINATION PAGE (No JavaScript Modal) ---
@app.route("/add_destination_form")
def add_destination_form():
    if 'admin' not in session: return redirect(url_for('login'))
    return render_template("add_destination.html")



# --- AUTH ROUTES ---
@app.route("/admin_login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form.get("username")
        pwd = request.form.get("password")
        conn = get_db()
        admin = conn.execute("SELECT * FROM admin WHERE username=?", (user,)).fetchone()
        conn.close()
        if admin and check_password_hash(admin['password'], pwd):
            session['admin'] = user
            return redirect(url_for('dashboard'))
        return render_template("admin_login.html", error="Invalid Credentials")
    return render_template("admin_login.html")

@app.route("/admin/logout")
def logout():
    session.pop('admin', None)
    return redirect(url_for('login'))

# --- DASHBOARD & MANAGEMENT ---
@app.route("/admin_dashboard")
def dashboard():
    if 'admin' not in session: return redirect(url_for('login'))
    conn = get_db()
    stats = {
        "users": conn.execute("SELECT COUNT(*) FROM users").fetchone()[0],
        "bookings": conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0],
        "destinations": conn.execute("SELECT COUNT(*) FROM destinations").fetchone()[0]
    }
    conn.close()
    return render_template("admin_dashboard.html", **stats)

@app.route("/admin_destination")
def destinations():
    if 'admin' not in session: return redirect(url_for('login'))
    conn = get_db()
    items = conn.execute("SELECT * FROM destinations").fetchall()
    conn.close()
    return render_template("admin_destination.html", destinations=items)

@app.route("/add_destination", methods=["POST"])
def add_dest():
    conn = get_db()
    conn.execute("INSERT INTO destinations (name, description, price) VALUES (?, ?, ?)",
                 (request.form.get('name'), request.form.get('description'), "₹5,000"))
    conn.commit()
    conn.close()
    return redirect(url_for('destinations'))

@app.route("/admin_users")
def users():
    if 'admin' not in session: return redirect(url_for('login'))
    conn = get_db()
    items = conn.execute("SELECT * FROM users").fetchall()
    conn.close()
    return render_template("admin_users.html", users=items)

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5001)