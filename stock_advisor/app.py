from flask import Flask, render_template, request, redirect, url_for, session
from user_management import UserProfileManager
from recommendation_engine import RecommendationEngine
import os
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "supersecretkey")

user_manager = UserProfileManager()
market_api_key = os.getenv("ALPHAVANTAGE_API_KEY")
news_api_key = os.getenv("NEWSAPI_API_KEY")
recommendation_engine = RecommendationEngine(market_api_key, news_api_key)

@app.route("/")
def home():
    print("Accessed home route")
    if "user_id" in session:
        print(f"User {session['user_id']} is logged in, redirecting to dashboard")
        return redirect(url_for("dashboard"))
    print("No user logged in, rendering login page")
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    user_id = request.form.get("user_id")
    print(f"Login attempt for user_id: {user_id}")
    if user_manager.get_user_profile(user_id):
        print(f"User {user_id} found, logging in")
        session["user_id"] = user_id
        return redirect(url_for("dashboard"))
    else:
        print(f"User {user_id} not found")
        return "User not found", 404

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        try:
            user_id = request.form.get("user_id")
            name = request.form.get("name")
            preferred_symbols = request.form.get("preferred_symbols", "").split(",")
            if user_manager.get_user_profile(user_id):
                return "User ID already exists", 400
            profile_data = {
                "name": name,
                "preferred_symbols": [s.strip() for s in preferred_symbols if s.strip()]
            }
            user_manager.add_or_update_user(user_id, profile_data)
            session["user_id"] = user_id
            return redirect(url_for("dashboard"))
        except Exception as e:
            print(f"Error during registration: {e}")
            return f"Registration failed: {e}", 500
    return render_template("register.html")
import asyncio

@app.route("/dashboard")
def dashboard():
    user_id = session.get("user_id")
    print(f"Accessed dashboard for user_id: {user_id}")
    if not user_id:
        print("No user_id in session, redirecting to home")
        return redirect(url_for("home"))
    profile = user_manager.get_user_profile(user_id)
    symbols = profile.get("preferred_symbols", [])
    recommendation = asyncio.run(recommendation_engine.generate_investment_advice(symbols))
    print(f"Generated recommendation for user {user_id}: {recommendation}")
    return render_template("dashboard.html", profile=profile, recommendation=recommendation)

@app.route("/logout")
def logout():
    print(f"User {session.get('user_id')} logging out")
    session.pop("user_id", None)
    return redirect(url_for("home"))

if __name__ == "__main__":
    print("Starting Flask app. Open your browser and go to http://127.0.0.1:5000/ to use the application.")
    app.run(debug=True)