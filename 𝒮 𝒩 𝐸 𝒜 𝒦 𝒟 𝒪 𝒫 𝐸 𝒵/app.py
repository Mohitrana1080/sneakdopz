from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash, check_password_hash

# -------------------- FLASK SETUP --------------------
app = Flask(__name__)
app.secret_key = "super_secret_key"  # Change this in production

# -------------------- DATABASE CONNECTION --------------------
def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="mohit",  # Your MySQL password
            database="sneakdopz"
        )
        return connection
    except Error as e:
        print("❌ Database connection error:", e)
        return None

# -------------------- HOME PAGE --------------------
@app.route('/')
def index():
    return render_template('index.html')

# -------------------- SIGNUP --------------------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        phone = request.form.get('phone')
        address = request.form.get('address')

        if not all([name, email, password, phone, address]):
            flash("Please fill in all fields.", "warning")
            return redirect(url_for('signup'))

        hashed_password = generate_password_hash(password)
        db = get_db_connection()
        if db:
            cursor = db.cursor()
            try:
                cursor.execute("""
                    INSERT INTO user (name, email, password, phone, address)
                    VALUES (%s, %s, %s, %s, %s)
                """, (name, email, hashed_password, phone, address))
                db.commit()
                flash("Registration successful! Please log in.", "success")
                return redirect(url_for('login'))
            except Error as e:
                db.rollback()
                if e.errno == 1062:
                    flash("Email already registered!", "danger")
                else:
                    flash(f"Database error: {e}", "danger")
            finally:
                cursor.close()
                db.close()
    return render_template('signup.html')

# -------------------- LOGIN --------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        db = get_db_connection()
        if db:
            cursor = db.cursor(dictionary=True)
            cursor.execute("SELECT * FROM user WHERE email = %s", (email,))
            user = cursor.fetchone()
            cursor.close()
            db.close()

            if user and check_password_hash(user['password'], password):
                session['user_id'] = user['id']
                session['user_name'] = user['name']
                flash(f"Welcome, {user['name']}!", "success")
                return redirect(url_for('shop'))
            else:
                flash("Invalid email or password.", "danger")
    return render_template('login.html')

# -------------------- LOGOUT --------------------
@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for('index'))

# -------------------- SHOP PAGE --------------------
@app.route('/shop')
def shop():
    if 'user_id' not in session:
        flash("Please log in to view the shop.", "warning")
        return redirect(url_for('login'))

    db = get_db_connection()
    shoes = []
    if db:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM shoes")
        shoes = cursor.fetchall()
        cursor.close()
        db.close()

    return render_template('Home.html', shoes=shoes)

# -------------------- ADD TO CART --------------------
@app.route('/add_to_cart/<int:shoe_id>', methods=['POST'])
def add_to_cart(shoe_id):
    if 'user_id' not in session:
        flash("Please log in to add items to your cart.", "warning")
        return redirect(url_for('login'))

    user_id = session['user_id']
    db = get_db_connection()
    if db:
        cursor = db.cursor()
        cursor.execute("SELECT * FROM cart WHERE user_id = %s AND shoe_id = %s", (user_id, shoe_id))
        existing_item = cursor.fetchone()

        if existing_item:
            cursor.execute("""
                UPDATE cart SET quantity = quantity + 1 WHERE user_id = %s AND shoe_id = %s
            """, (user_id, shoe_id))
        else:
            cursor.execute("""
                INSERT INTO cart (user_id, shoe_id, quantity) VALUES (%s, %s, 1)
            """, (user_id, shoe_id))
        db.commit()
        cursor.close()
        db.close()

        flash("Item added to cart!", "success")
        return redirect(url_for('view_cart'))  # ✅ Use correct endpoint

# -------------------- CART PAGE --------------------
@app.route('/cart')
def view_cart():
    if 'user_id' not in session:
        flash("Please log in to view your cart.", "warning")
        return redirect(url_for('login'))

    db = get_db_connection()
    cart_items = []
    total = 0
    if db:
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT c.id AS cart_id, s.name, s.price, c.quantity, (s.price * c.quantity) AS total
            FROM cart c
            JOIN shoes s ON c.shoe_id = s.id
            WHERE c.user_id = %s
        """, (session['user_id'],))
        cart_items = cursor.fetchall()
        total = sum(item['total'] for item in cart_items)
        cursor.close()
        db.close()

    return render_template('cart.html', cart_items=cart_items, total=total)

# -------------------- CONTACT PAGE --------------------
@app.route('/contact')
def contact():
    return render_template('Contact.html')

# -------------------- CATEGORY PAGES --------------------
@app.route('/casuals')
def casuals_shoes():
    if 'user_id' not in session:
        flash("Please log in to view Casual Shoes.", "warning")
        return redirect(url_for('login'))
    return render_template('casuals_shoes.html')

@app.route('/leather')
def leather():
    if 'user_id' not in session:
        flash("Please log in to view Leather Shoes.", "warning")
        return redirect(url_for('login'))
    return render_template('leather.html')

@app.route('/running')
def running():
    if 'user_id' not in session:
        flash("Please log in to view Running Shoes.", "warning")
        return redirect(url_for('login'))
    return render_template('running.html')

# -------------------- API CART --------------------
@app.route('/api/cart')
def api_cart():
    if 'user_id' not in session:
        return jsonify({"cart": [], "total": 0})

    db = get_db_connection()
    if not db:
        return jsonify({"cart": [], "total": 0})

    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT s.name, s.price, c.quantity AS qty
        FROM cart c
        JOIN shoes s ON c.shoe_id = s.id
        WHERE c.user_id = %s
    """, (session['user_id'],))
    cart = cursor.fetchall()
    total = sum(item['price'] * item['qty'] for item in cart)
    cursor.close()
    db.close()

    return jsonify({"cart": cart, "total": total})

@app.route('/api/cart/clear', methods=['POST'])
def api_clear_cart():
    if 'user_id' not in session:
        return jsonify({"message": "Not logged in"}), 401

    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("DELETE FROM cart WHERE user_id = %s", (session['user_id'],))
    db.commit()
    cursor.close()
    db.close()

    return jsonify({"message": "Cart cleared successfully"})

@app.route('/api/place_order', methods=['POST'])
def api_place_order():
    data = request.get_json()
    name = data.get('name')
    email = data.get('email')
    phone = data.get('phone')
    address = data.get('address')

    # Here you can save to DB or send an email notification
    print("New Order Received:", name, email, phone, address)

    return jsonify({"message": "Order placed successfully!"}), 200


# -------------------- RUN APP --------------------
if __name__ == '__main__':
    app.run(debug=True)
