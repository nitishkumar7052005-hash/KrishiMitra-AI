
from flask import (
    Flask, render_template, redirect, url_for,
    request, jsonify, session, Response, stream_with_context
)

from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash

from utils.chatbot import stream_gemini
from utils.chatbot import ask_gemini
from utils.weather_api import get_weather, get_farming_advice
from flask_cors import CORS
from config import Config
from utils.disease_detection import predict_disease
from utils.recommendations import get_recommendations

import sqlite3
import os
from datetime import datetime


app = Flask(__name__)
app.config.from_object(Config)

# Session Secret Key
app.secret_key = (
    app.config.get("SECRET_KEY")
    or os.environ.get("SECRET_KEY")
    or "krishimitra-development-secret-change-before-deployment"
)

CORS(app)


# =====================================
# DATABASE PATHS
# =====================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(BASE_DIR, "history.db")
USER_DB_PATH = os.path.join(BASE_DIR, "users.db")


# =====================================
# DETECTION HISTORY DATABASE
# =====================================

def init_history_db():

    with sqlite3.connect(DB_PATH) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS detection_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                disease TEXT NOT NULL,
                confidence REAL NOT NULL,
                date TEXT NOT NULL
            )
        """)


init_history_db()


# =====================================
# USER DATABASE
# =====================================

def init_user_db():

    with sqlite3.connect(USER_DB_PATH) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


init_user_db()


# =====================================
# LOGIN REQUIRED DECORATOR
# =====================================

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if "user_id" not in session:

            if request.path in [
                "/predict",
                "/chat",
                "/chat-stream"
            ]:
                return jsonify({
                    "success": False,
                    "message": "Please login first."
                }), 401

            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


# =====================================
# HOME
# =====================================

@app.route("/")
def home():

    if "user_id" in session:
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


# =====================================
# REGISTER
# =====================================

@app.route("/register", methods=["GET", "POST"])
def register():

    error = None

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not full_name or not email or not password:

            error = "All fields are required."

        elif len(password) < 6:

            error = "Password must contain at least 6 characters."

        else:

            try:

                with sqlite3.connect(USER_DB_PATH) as conn:

                    conn.execute("""
                        INSERT INTO users
                        (full_name, email, password, created_at)
                        VALUES (?, ?, ?, ?)
                    """, (
                        full_name,
                        email,
                        generate_password_hash(password),
                        datetime.now().strftime("%d-%m-%Y %I:%M %p")
                    ))

                return redirect(url_for("login"))

            except sqlite3.IntegrityError:

                error = "This email is already registered."

    return render_template("register.html", error=error)


# =====================================
# LOGIN
# =====================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:
        return redirect(url_for("dashboard"))

    error = None

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        with sqlite3.connect(USER_DB_PATH) as conn:

            conn.row_factory = sqlite3.Row

            user = conn.execute("""
                SELECT * FROM users
                WHERE email = ?
            """, (email,)).fetchone()

        if user and check_password_hash(user["password"], password):

            session.clear()

            session["user_id"] = user["id"]
            session["full_name"] = user["full_name"]
            session["email"] = user["email"]

            return redirect(url_for("dashboard"))

        error = "Invalid email or password."

    return render_template("login.html", error=error)


# =====================================
# MY PROFILE
# =====================================

@app.route("/profile")
@login_required
def profile():

    with sqlite3.connect(USER_DB_PATH) as conn:

        conn.row_factory = sqlite3.Row

        user = conn.execute("""
            SELECT id, full_name, email, created_at
            FROM users
            WHERE id = ?
        """, (session["user_id"],)).fetchone()

    if not user:

        session.clear()

        return redirect(url_for("login"))

    return render_template("profile.html", user=user)


# =====================================
# LOGOUT
# =====================================

@app.route("/logout", methods=["POST"])
@login_required
def logout():

    session.clear()

    return redirect(url_for("login"))


# =====================================
# DASHBOARD
# =====================================

@app.route("/dashboard")
@login_required
def dashboard():

    return render_template("dashboard.html")


# =====================================
# DISEASE DETECTION
# =====================================

@app.route("/detection")
@login_required
def detection():

    return render_template("detection.html")


# =====================================
# TREATMENT GUIDE
# =====================================

@app.route("/treatment")
@login_required
def treatment():

    disease = request.args.get("disease", "")

    recommendations = None

    if disease:
        recommendations = get_recommendations(disease)

    return render_template(
        "treatment.html",
        disease=disease,
        recommendations=recommendations
    )


# =====================================
# WEATHER
# =====================================

@app.route("/weather", methods=["GET", "POST"])
@login_required
def weather():

    weather_data = None
    error = None
    farming_advice = []

    if request.method == "POST":

        city = request.form.get("city", "").strip()

        if city:

            result = get_weather(city)

            if result["success"]:

                weather_data = result

                farming_advice = get_farming_advice(weather_data)

            else:

                error = result["message"]

        else:

            error = "Please enter a city name."

    return render_template(
        "weather.html",
        weather_data=weather_data,
        error=error,
        farming_advice=farming_advice
    )


# =====================================
# AI CHATBOT
# =====================================

@app.route("/chatbot")
@login_required
def chatbot():

    return render_template("chatbot.html")


@app.route("/chat", methods=["POST"])
@login_required
def chat():

    data = request.get_json()

    if not data or not data.get("message", "").strip():

        return jsonify({
            "success": False,
            "message": "Please enter your question."
        }), 400

    question = data["message"].strip()

    try:

        answer = ask_gemini(question)

        return jsonify({
            "success": True,
            "answer": answer
        })

    except Exception as error:

        print("Chat Error:", error)

        return jsonify({
            "success": False,
            "message": "Unable to process your question."
        }), 500


# =====================================
# DETECTION HISTORY
# =====================================

@app.route("/history")
@login_required
def history():

    with sqlite3.connect(DB_PATH) as conn:

        conn.row_factory = sqlite3.Row

        records = conn.execute("""
            SELECT * FROM detection_history
            ORDER BY id DESC
        """).fetchall()

    return render_template(
        "history.html",
        history=records
    )


# =====================================
# DELETE SINGLE HISTORY RECORD
# =====================================

@app.route("/delete-history/<int:record_id>", methods=["POST"])
@login_required
def delete_history(record_id):

    with sqlite3.connect(DB_PATH) as conn:

        conn.execute(
            "DELETE FROM detection_history WHERE id = ?",
            (record_id,)
        )

    return redirect(url_for("history"))


# =====================================
# CLEAR ALL HISTORY
# =====================================

@app.route("/clear-history", methods=["POST"])
@login_required
def clear_history():

    with sqlite3.connect(DB_PATH) as conn:

        conn.execute("DELETE FROM detection_history")

    return redirect(url_for("history"))


# =====================================
# AI DISEASE PREDICTION API
# =====================================

@app.route("/predict", methods=["POST"])
@login_required
def predict():

    if "image" not in request.files:

        return jsonify({
            "success": False,
            "message": "Please upload a crop image."
        }), 400

    image = request.files["image"]

    if image.filename == "":

        return jsonify({
            "success": False,
            "message": "No image selected."
        }), 400

    allowed_extensions = {"jpg", "jpeg", "png"}

    extension = image.filename.rsplit(".", 1)[-1].lower()

    if "." not in image.filename or extension not in allowed_extensions:

        return jsonify({
            "success": False,
            "message": "Only JPG and PNG images are allowed."
        }), 400

    try:

        result = predict_disease(image)

        # Save Detection History

        with sqlite3.connect(DB_PATH) as conn:

            conn.execute("""
                INSERT INTO detection_history
                (disease, confidence, date)
                VALUES (?, ?, ?)
            """, (
                result["disease"],
                result["confidence"],
                datetime.now().strftime("%d-%m-%Y %I:%M %p")
            ))

        return jsonify({
            "success": True,
            **result
        })

    except Exception as error:

        print("Prediction Error:", error)

        return jsonify({
            "success": False,
            "message": "Image prediction failed. Please try again."
        }), 500


# =====================================
# GEMINI STREAMING CHAT
# =====================================

@app.route("/chat-stream", methods=["POST"])
@login_required
def chat_stream():

    data = request.get_json()

    if not data or not data.get("message", "").strip():

        return jsonify({
            "success": False,
            "message": "Please enter your question."
        }), 400

    question = data["message"].strip()

    def generate():

        try:

            for chunk in stream_gemini(question):
                yield chunk

        except Exception as error:

            print("Gemini Streaming Error:", error)

            yield "\n\nSorry, AI assistant is temporarily unavailable."

    return Response(
        stream_with_context(generate()),
        content_type="text/plain; charset=utf-8"
    )


# =====================================
# RUN FLASK APPLICATION
# =====================================

if __name__ == "__main__":

    app.run(debug=True)
