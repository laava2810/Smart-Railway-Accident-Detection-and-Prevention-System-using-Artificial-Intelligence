from flask import Flask, render_template, request, redirect, url_for
import os
import json
import subprocess

app = Flask(__name__)

# 🔐 Login credentials
USERNAME = "admin"
PASSWORD = "rail123"


# ---------------- LOGIN ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form.get("username")
        pwd = request.form.get("password")

        if user == USERNAME and pwd == PASSWORD:
            return redirect(url_for("dashboard"))
        else:
            return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# ---------------- START AI (CAMERA) ----------------
@app.route("/start_ai")
def start_ai():
    try:
        subprocess.Popen(["python", "code/detect_obstacle.py"])
    except Exception as e:
        print("Error starting AI:", e)

    return redirect(url_for("dashboard"))


# ---------------- STATUS API ----------------
@app.route("/status")
def status():
    try:
        with open("status.json") as f:
            data = json.load(f)
    except:
        data = {
            "obstacle": "No data",
            "risk": "SAFE",
            "env": "Normal",
            "weather": "Clear"
        }

    return data


# ---------------- DETECTIONS PAGE ----------------
@app.route("/detections")
def detections():
    path = os.path.join("static", "detections", "obstacle")

    images = []
    if os.path.exists(path):
        images = os.listdir(path)

    images = images[::-1]  # latest first

    return render_template("detections.html", images=images)


# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)