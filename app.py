from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
import threading
import time

app = Flask(__name__)
app.secret_key = "secret123"

# ---------- DATABASE ----------
def init_db():
    conn = sqlite3.connect("users.db")
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            password TEXT,
            age INTEGER,
            height REAL,
            weight REAL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# ---------- BMI ----------
def calculate_bmi(weight, height):
    height = height / 100
    return round(weight / (height * height), 2)

def bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Healthy weight"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"

# ---------- AI DIET ----------
def diet_plan(age, bmi):
    if age < 13:
        group = "Kids"
        food = "Milk, Fruits, Eggs, Rice, Vegetables"
    elif age < 20:
        group = "Teen"
        food = "Protein foods, Paneer, Fruits, Chapati"
    elif age < 50:
        group = "Adult"
        food = "Salads, Brown rice, Dal, Fruits"
    else:
        group = "Old"
        food = "Light food, Soup, Fruits, Soft vegetables"

    if bmi < 18.5:
        extra = "Increase calories (Banana, Milk, Nuts)"
    elif bmi < 25:
        extra = "Maintain (Balanced Indian diet)"
    else:
        extra = "Reduce weight (Salads, Avoid fried food)"

    return group, food, extra

# ---------- REMINDER ----------
def reminder(name):
    while True:
        time.sleep(60)  # every 1 minute
        print(f"Reminder for {name}: Time to eat healthy food!")

# ---------- ROUTES ----------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        name = request.form["name"]
        password = request.form["password"]
        conn = sqlite3.connect("users.db")
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE name=? AND password=?", (name, password))
        user = cur.fetchone()
        conn.close()
        if user:
            session["user"] = user[1]
            flash("Login Successful!", "success")
            threading.Thread(target=reminder, args=(name,), daemon=True).start()
            return redirect("/dashboard")
        else:
            flash("Invalid Login", "error")
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        data = (
            request.form["name"],
            request.form["password"],
            int(request.form["age"]),
            float(request.form["height"]),
            float(request.form["weight"])
        )
        conn = sqlite3.connect("users.db")
        cur = conn.cursor()
        cur.execute("INSERT INTO users(name,password,age,height,weight) VALUES(?,?,?,?,?)", data)
        conn.commit()
        conn.close()
        flash("Registered Successfully!", "success")
        return redirect("/")
    return render_template("register.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")
    conn = sqlite3.connect("users.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE name=?", (session["user"],))
    user = cur.fetchone()
    conn.close()

    bmi = calculate_bmi(user[5], user[4])
    category = bmi_category(bmi)
    group, food, extra = diet_plan(user[3], bmi)

    return render_template("dashboard.html", user=user, bmi=bmi, category=category, group=group, food=food, extra=extra)

@app.route("/forgot", methods=["GET", "POST"])
def forgot():
    if request.method == "POST":
        name = request.form["name"]
        conn = sqlite3.connect("users.db")
        cur = conn.cursor()
        cur.execute("SELECT password FROM users WHERE name=?", (name,))
        user = cur.fetchone()
        conn.close()
        if user:
            flash(f"Your password is: {user[0]}", "success")
        else:
            flash("User not found", "error")
        return redirect("/")
    return render_template("forgot.html")

@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("Logged out successfully", "success")
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)