from flask import Flask, render_template, request, redirect, session, url_for, send_file
import mysql.connector
from encoder import encode_input
import pickle
import pandas as pd
import requests
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os
import re
from flask import flash
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib.units import inch

from reportlab.lib.colors import black, green, red, grey
from reportlab.lib.enums import TA_CENTER

import matplotlib.pyplot as plt

from datetime import datetime
app = Flask(__name__)
app.secret_key = "fertilizer_secret_key"


# ================= DATABASE =================

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="fertilizer_db"
)

cursor = conn.cursor(dictionary=True)


# ================= LOAD MODEL =================

model = pickle.load(open("model/fertilizer_model.pkl", "rb"))


# ================= WEATHER API =================

API_KEY = "8137f079df85e6c69d301fdf548e1368"

def get_weather(city):

    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

        response = requests.get(url)

        data = response.json()

        print("Weather API Response:", data)  # DEBUG

        if response.status_code != 200:
            return 25, 50, 0   # default values

        temperature = data["main"]["temp"]
        humidity = data["main"]["humidity"]

        rainfall = 0
        if "rain" in data:
            rainfall = data["rain"].get("1h", 0)

        return temperature, humidity, rainfall

    except:
        return 25, 50, 0


# ================= RECOMMENDATION =================

def get_recommendation(result):

    if result == "Overuse":

        return """Reduce fertilizer usage immediately.
Use organic fertilizer.
Test soil nutrients regularly.
Avoid excess Nitrogen."""

    else:

        return """Fertilizer usage is optimal.
Continue current usage.
Monitor soil regularly."""


# ================= HOME =================

@app.route("/")
def home():

    return render_template("home.html")


# ================= REGISTER =================

@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]
        
        # Gmail validation
        if not re.match(r'^[a-zA-Z0-9._%+-]+@gmail\.com$', email):
            flash("Email must be in @gmail.com format")
            return redirect('/register')

        # Password validation
        if len(password) < 6:
            flash("Password must be at least 6 characters")
            return redirect('/register')

        cursor.execute(
            "INSERT INTO users(name,email,password) VALUES(%s,%s,%s)",
            (name,email,password)
        )

        flash("Registration Successfully Done!")
        conn.commit()

        return redirect("/login")

    return render_template("register.html")


# ================= LOGIN =================

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        cursor.execute(
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email,password)
        )

        user = cursor.fetchone()

        if user:

            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["email"] = user["email"]

            flash("Login Successful")
            return redirect("/dashboard")

        else:

            return render_template("login.html", error="Invalid email or password")

    return render_template("login.html")


# ================= ADMIN LOGIN =================

@app.route("/admin", methods=["GET","POST"])
def admin():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        cursor.execute(
            "SELECT * FROM admin WHERE username=%s AND password=%s",
            (username,password)
        )

        admin = cursor.fetchone()

        if admin:

            session["admin"] = True

            return redirect("/admin_dashboard")

        else:

            return render_template("admin_login.html", error="Invalid admin login")

    return render_template("admin_login.html")


# ================= DASHBOARD =================

@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:

        return redirect("/login")

    return render_template("dashboard.html", name=session["name"])


# ================= PREDICTION =================

@app.route("/predict", methods=["POST"])
def predict():

    if "user_id" not in session:

        return redirect("/login")

    soil = request.form["soil"]
    crop = request.form["crop"]
    fertilizer = request.form["fertilizer"]
    soil_encoded, crop_encoded, fert_encoded = encode_input(
    soil, crop, fertilizer
)

    city = request.form["city"]

    nitrogen = float(request.form["nitrogen"])
    phosphorus = float(request.form["phosphorus"])
    potassium = float(request.form["potassium"])
    ph = float(request.form["ph"])


    temperature, humidity, rainfall = get_weather(city)


    # Model input as DataFrame
    input_df = pd.DataFrame([{

    "Soil_color": soil_encoded,
    "Nitrogen": nitrogen,
    "Phosphorus": phosphorus,
    "Potassium": potassium,
    "pH": ph,
    "Rainfall": rainfall,
    "Temperature": temperature,
    "Crop": crop_encoded,
    "Fertilizer": fert_encoded

}])


    prediction = model.predict(input_df)[0]


    result = "Overuse" if prediction == 1 else "Optimal"

    recommendation = get_recommendation(result)


    cursor.execute("""
        INSERT INTO predictions(
        user_id, soil_color, nitrogen, phosphorus,
        potassium, ph, crop, fertilizer,
        temperature, rainfall, result)
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """,(session["user_id"], soil, nitrogen, phosphorus,
         potassium, ph, crop, fertilizer,
         temperature, rainfall, result))

    conn.commit()


    session["result"] = result
    session["recommendation"] = recommendation


    return render_template("result.html",
                       result=result,
                       recommendation=recommendation,
                       temperature=temperature,
                       rainfall=rainfall,
                       humidity=humidity)


# ================= DOWNLOAD REPORT =================

@app.route("/download_report")
def download_report():

    user_id = session["user_id"]

    # Get latest prediction
    cursor.execute("""
        SELECT *
        FROM predictions
        WHERE user_id=%s
        ORDER BY id DESC LIMIT 1
    """, (session["user_id"],))

    data = cursor.fetchone()

    # Recommendation logic
    if data["result"] == "Overuse":
        recommendation = "Reduce fertilizer quantity. Use organic fertilizer. Excess fertilizer may damage soil and crop."
        result_color = red
    else:
        recommendation = "Fertilizer use is optimal. Maintain the current level."
        result_color = green

    # File name
    file_path = "fertilizer_report.pdf"

    # Create PDF
    doc = SimpleDocTemplate(
        file_path,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    # Styles
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        name="TitleStyle",
        fontSize=22,
        alignment=TA_CENTER,
        textColor=green,
        spaceAfter=20
    )

    normal_style = ParagraphStyle(
        name="NormalStyle",
        fontSize=12,
        spaceAfter=10
    )

    result_style = ParagraphStyle(
        name="ResultStyle",
        fontSize=14,
        textColor=result_color,
        spaceAfter=15
    )

    # Elements container
    elements = []

    # Title
    elements.append(Paragraph(
        "<b>Fertilizer Overuse Detection Report</b>",
        title_style
    ))

    # User info
    elements.append(Paragraph(
        f"<b>Name:</b> {session.get('name','User')}",
        normal_style
    ))

    elements.append(Paragraph(
        f"<b>Date:</b> {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}",
        normal_style
    ))

    elements.append(Spacer(1,10))

    # Table data
    table_data = [

    ["Crop", data["crop"]],
    ["Soil Color", data["soil_color"]],
    ["Fertilizer", data["fertilizer"]],
    ["Nitrogen (N)", data["nitrogen"]],
    ["Phosphorus (P)", data["phosphorus"]],
    ["Potassium (K)", data["potassium"]],
    ["pH", data["ph"]],
    ["Temperature (°C)", data["temperature"]],
    ["Rainfall (mm)", data["rainfall"]]
    ]
        
            

    # Create table
    table = Table(table_data, colWidths=[200, 300])

    table.setStyle(TableStyle([

        ('BACKGROUND',(0,0),(-1,0),"#2c4a6b"),
        ('TEXTCOLOR',(0,0),(-1,0),'white'),
        ('ALIGN',(0,0),(0,-1),'LEFT'),
        ('ALIGN',(1,0),(1,-1),'LEFT'),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),
        
        ('BACKGROUND',(0,1),(-1,1),'#f9f9f9'),

        ('GRID',(0,0),(-1,-1),1,black)

    ]))

    elements.append(table)

    elements.append(Spacer(1,20))

    # Prediction result
    elements.append(Paragraph(
        f"<b>Prediction Result:</b> {data['result']}",
        result_style
    ))

    # Recommendation
    elements.append(Paragraph(
        f"<b>Recommendation:</b> {recommendation}",
        normal_style
    ))

    elements.append(Spacer(1,30))

    # Footer
    elements.append(Paragraph(
        "<i>This is a system generated report.</i>",
        normal_style
    ))

    # Build PDF
    doc.build(elements)

    return send_file(file_path, as_attachment=True)


# ================= ADMIN DASHBOARD =================

@app.route("/admin_dashboard")
def admin_dashboard():

    # 🔐 Admin session check
    if "admin" not in session:
        return redirect("/admin")

    # 🔎 Search & Pagination
    search = request.args.get("search", "")
    

    # 📊 Count Boxes
    cursor.execute("SELECT COUNT(*) as total FROM predictions")
    total_count = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) as total FROM predictions WHERE result='Overuse'")
    overuse_count = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) as total FROM predictions WHERE result='Optimal'")
    optimal_count = cursor.fetchone()["total"]

    # 🔍 Search 
    query = """
        SELECT * FROM predictions
        WHERE crop LIKE %s OR soil_color LIKE %s
        ORDER BY created_at DESC
    """
    cursor.execute(query, (f"%{search}%", f"%{search}%"))
    predictions = cursor.fetchall()


    # 👥 Users Data
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()

    return render_template("admin_dashboard.html",
                           users=users,
                           predictions=predictions,
                           total_count=total_count,
                           overuse_count=overuse_count,
                           optimal_count=optimal_count
                           )


# ================= LOGOUT =================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")


# ================= RUN =================

if __name__ == "__main__":

    app.run(debug=True)