from flask import Flask, render_template, request, redirect, session, Response
import sqlite3
from datetime import datetime, timedelta
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.secret_key = "secret123"
app.permanent_session_lifetime = timedelta(minutes=15)

DB = "database.db"

# Upload folder
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------------- DB ----------------
def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        role TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS cards (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        card_type TEXT,
        holder_name TEXT,
        card_number TEXT UNIQUE,
        issue_date TEXT,
        expiry_date TEXT,
        is_verified INTEGER DEFAULT 0,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------- HELPERS ----------------
def user_only(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get("role") != "user":
            return redirect("/")
        return f(*args, **kwargs)
    return wrapper

def mask_card(num):
    if len(num) > 4:
        return "**** **** **** " + num[-4:]
    return num

# ---------------- AUTH ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=?", (username,))
        user = cur.fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session.permanent = True
            session["user_id"] = user["id"]
            session["role"] = user["role"]
            return redirect("/dashboard")
        else:
            error = "Invalid credentials"

    return render_template("login.html", error=error)

@app.route("/register", methods=["GET", "POST"])
def register():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        hashed = generate_password_hash(password)

        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute("INSERT INTO users(username, password, role) VALUES(?, ?, 'user')",
                        (username, hashed))
            conn.commit()
            conn.close()
            return redirect("/")
        except sqlite3.IntegrityError:
            error = "Username already exists"

    return render_template("register.html", error=error)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
@user_only
def dashboard():
    return render_template("dashboard.html")

# ---------------- ADD CARD ----------------
@app.route("/add_card", methods=["GET", "POST"])
@user_only
def add_card():
    if request.method == "POST":
        user_id = session.get("user_id")  # ✅ auto user

        card_type = request.form["card_type"].lower()
        holder_name = request.form["holder_name"]
        card_number = request.form["card_number"]
        issue_date = request.form["issue_date"]
        expiry_date = request.form["expiry_date"]

        conn = get_db()
        cur = conn.cursor()

        # ✅ check duplicate
        cur.execute("SELECT * FROM cards WHERE card_number=?", (card_number,))
        if cur.fetchone():
            conn.close()
            return "❌ Card already exists"

        # ✅ image upload
        file = request.files.get("card_image")
        if file and file.filename != "":
            filename = f"{card_number}_{card_type}.jpg"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

        # ✅ insert
        cur.execute("""
            INSERT INTO cards(user_id, card_type, holder_name, card_number, issue_date, expiry_date, is_verified)
            VALUES (?, ?, ?, ?, ?, ?, 0)
        """, (user_id, card_type, holder_name, card_number, issue_date, expiry_date))

        conn.commit()
        conn.close()

        return redirect("/profile")

    return render_template("add_card.html")

# ---------------- VERIFY CARD ----------------
@app.route("/verify", methods=["GET", "POST"])
@user_only
def verify():
    result = None
    image_name = None

    if request.method == "POST":
        value = request.form["value"]
        card_type = request.form["card_type"].lower()

        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            SELECT * FROM cards 
            WHERE card_type=? AND (card_number=? OR holder_name=?)
        """, (card_type, value, value))

        card = cur.fetchone()

        if not card:
            result = "❌ Card not found"
        else:
            expiry = datetime.strptime(card["expiry_date"], "%Y-%m-%d")

            image_name = f"uploads/{card['card_number']}_{card['card_type']}.jpg"

            if datetime.today() > expiry:
                result = "❌ Card Expired"
                
                
                from email.message import EmailMessage
                import smtplib
                import random
                
                # Email config (use environment variables in production)
                EMAIL_ADDRESS = 'abinayaj030@gmail.com'
                EMAIL_PASSWORD = 'ivow xxac zxtp xxog'
                EMAIL_RECEIVER = 'abinayaj030@gmail.com'
                
                def send_alert_email(status, user_email):
                    # List of possible reasons for system overload
                    reasons = [
                        "Expired",
                        "Invalid",
                    ]
                    
                    overload_reason = random.choice(reasons)
                
                    subject = f"⚠️ Expire Alert: {status} - {overload_reason}"
                    body = f"""
                Alert Triggered!
                
                Predicted Class: {status}
                Reason: {overload_reason}
                
                Please take immediate action if necessary.
                """
                
                    msg = EmailMessage()
                    msg['Subject'] = subject
                    msg['From'] = EMAIL_ADDRESS   # safer to use logged-in email
                    msg['To'] = EMAIL_RECEIVER
                    msg.set_content(body)
                
                    try:
                        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
                            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
                            smtp.send_message(msg)
                            print("Email sent successfully.")
                    except Exception as e:
                        print("Failed to send email:", e)
                
                
                # Example usage
                prediction = 'Found Card Expired'
                user_email = 'abinayaj030@gmail.com'
                
                send_alert_email(prediction, user_email)



            else:
                result = "✅ Card Valid"

                # Mark verified
                cur.execute("UPDATE cards SET is_verified=1 WHERE id=?", (card["id"],))
                conn.commit()

        conn.close()

    return render_template("verify.html", result=result, image=image_name)

# ---------------- PROFILE ----------------
from datetime import datetime  # make sure this is imported

@app.route("/profile")
@user_only
def profile():
    user_id = session.get("user_id")

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM cards WHERE user_id=?", (user_id,))
    cards = cur.fetchall()
    conn.close()

    # ✅ ADD THIS LINE
    current_date = datetime.today().strftime("%Y-%m-%d")

    return render_template(
        "profile.html",
        cards=cards,
        mask=mask_card,
        current_date=current_date  # ✅ PASS TO TEMPLATE
    )

# ---------------- EXPORT CSV ----------------
@app.route("/export")
@user_only
def export():
    user_id = session.get("user_id")

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT card_type, holder_name, card_number, expiry_date FROM cards WHERE user_id=?", (user_id,))
    rows = cur.fetchall()
    conn.close()

    def generate():
        yield "card_type,holder_name,card_number,expiry_date\n"
        for r in rows:
            yield f"{r['card_type']},{r['holder_name']},{r['card_number']},{r['expiry_date']}\n"

    return Response(generate(), mimetype="text/csv")

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)