from flask import Flask, render_template, request, redirect, session, Response, jsonify
import cv2
import numpy as np
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
import subprocess
import time
import sqlite3

app = Flask(__name__)
app.secret_key = "securekey"

# -----------------------------
# INIT DATABASE
# -----------------------------
def init_db():
    conn = sqlite3.connect("spycam.db")
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            time TEXT,
            x INTEGER,
            y INTEGER,
            radius INTEGER,
            risk INTEGER
        )
    """)

    conn.commit()
    conn.close()

# -----------------------------
# GLOBAL VARIABLES
# -----------------------------
cap = cv2.VideoCapture(0)
detecting = False
detections = []
risk_score = 0
last_email_time = 0

last_scan_time = 0
cached_net = 0
cached_bt = 0
# -----------------------------
# NETWORK SCAN
# -----------------------------
def scan_network():
    try:
        result = subprocess.getoutput("arp -a")
        return result.count("dynamic")
    except:
        return 0

# -----------------------------
# BLUETOOTH SCAN (IMPROVED)
# -----------------------------
def scan_bluetooth():
    try:
        result = subprocess.getoutput("powershell \"Get-PnpDevice -Class Bluetooth | Where-Object {$_.Status -eq 'OK'}\"")
        return result.lower().count("ok")
    except:
        return 0

# -----------------------------
# RISK CALCULATION
# -----------------------------
def calculate_risk(cam, net, bt):
    score = 0
    if cam > 0:
        score += 50 + cam * 10
    score += net * 5
    score += bt * 3
    return min(score, 100)

# -----------------------------
# EMAIL ALERT
# -----------------------------
def send_alert(risk):
    global last_email_time

    if time.time() - last_email_time < 50:
        return

    try:
        sender = "12302080701051@mbit.edu.in"
        password = "iktjrokvysjtjscsa"
        receiver = "12302080701052@mbit.edu.in"

        msg = MIMEText(f"⚠ SpyCam Alert! Risk: {risk}")
        msg['Subject'] = "SpyCam Alert"
        msg['From'] = sender
        msg['To'] = receiver

        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender, password)
        server.sendmail(sender, receiver, msg.as_string())
        server.quit()

        last_email_time = time.time()
    except:
        print("Email failed")

# -----------------------------
# DETECTION
# -----------------------------
def detect_lens(frame):
    global detections

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (7, 7), 1.5)

    circles = cv2.HoughCircles(
        blur,
        cv2.HOUGH_GRADIENT,
        dp=1.2,
        minDist=80,
        param1=120,
        param2=35,
        minRadius=10,
        maxRadius=30
    )

    camera_count = 0

    if circles is not None:
        circles = np.uint16(np.around(circles))

        for (x, y, r) in circles[0, :]:

            # Safe ROI
            y1 = max(0, y-r)
            y2 = min(gray.shape[0], y+r)
            x1 = max(0, x-r)
            x2 = min(gray.shape[1], x+r)

            roi = gray[y1:y2, x1:x2]

            if roi.size == 0:
                continue

            # -------- KEY FEATURES --------
            mean_val = np.mean(roi)

            _, thresh = cv2.threshold(roi, 210, 255, cv2.THRESH_BINARY)
            white_pixels = cv2.countNonZero(thresh)

            edges = cv2.Canny(roi, 80, 200)
            edge_pixels = cv2.countNonZero(edges)

            # -------- STRICT CONDITION --------
            if (
                40 < mean_val < 150 and     # not too bright / not too dark
                white_pixels > 8 and        # reflection present
                edge_pixels > 40            # strong structure
            ):
                camera_count += 1

                cv2.circle(frame, (x, y), r, (0, 0, 255), 2)
                cv2.putText(frame, "CAM", (x-15, y-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 2)

                detections.append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "x": int(x),
                    "y": int(y),
                    "radius": int(r)
                })

            else:
                # ignore noise
                cv2.circle(frame, (x, y), r, (80, 80, 80), 1)

    return frame, camera_count
# -----------------------------
# VIDEO STREAM
# -----------------------------
def generate_frames():
    global detecting, risk_score, last_scan_time, cached_net, cached_bt

    while True:
        success, frame = cap.read()

        if not success:
            continue

        camera_count = 0

        if detecting:
            frame = cv2.resize(frame, (640, 480))  # 🔥 reduce lag
            frame = cv2.convertScaleAbs(frame, alpha=1.2, beta=15)

            frame, camera_count = detect_lens(frame)

            # ✅ Run network scan every 5 seconds ONLY
            if time.time() - last_scan_time > 5:
                cached_net = scan_network()
                cached_bt = scan_bluetooth()
                last_scan_time = time.time()

            risk_score = calculate_risk(camera_count, cached_net, cached_bt)

            if risk_score > 70:
                send_alert(risk_score)

        _, buffer = cv2.imencode('.jpg', frame)
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' +
               buffer.tobytes() + b'\r\n')
        
# -----------------------------
# ROUTES
# -----------------------------
@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == "jay" and request.form["password"] == "jay@123":
            session["user"] = "jay"
            return redirect("/dashboard")
        return render_template("login.html", error="Invalid login")
    return render_template("login.html")


@app.route("/register", methods=["POST"])
def register():
    username = request.form.get("username")
    password = request.form.get("password")
    email = request.form.get("email")
    
    # Simple validation
    if not username or not password:
        return render_template("login.html", error="Username and password required", show_register=True)
    

    return render_template("login.html", success="Registration successful! Please login.")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")
    return render_template("dashboard.html", username=session["user"])

@app.route("/profile")
def profile():
    if "user" not in session:
        return redirect("/")

    conn = sqlite3.connect("spycam.db")
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    c.execute("""
        SELECT * FROM logs
        WHERE username=?
        ORDER BY id DESC LIMIT 20
    """, (session["user"],))

    logs = c.fetchall()
    conn.close()

    user = {
        "username": session["user"],
        "email": "tirgarjay3016@gmail.com",
        "created": "2026-01-01"
    }

    return render_template("profile.html", logs=logs, user=user)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/start_detection")
def start_detection():
    global detecting
    detecting = True
    return jsonify({"status":"started"})

@app.route("/stop_detection")
def stop_detection():
    global detecting
    detecting = False
    return jsonify({"status":"stopped"})

@app.route("/video_feed")
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route("/api/dashboard_data")
def api_data():
    return jsonify({
        "detections": len(detections),
        "risk": risk_score,
        "net_devices": scan_network(),
        "bt_devices": scan_bluetooth(),
        "recent": detections[-10:]
    })

# -----------------------------
# SAVE TO DATABASE (FIXED)
# -----------------------------
@app.route("/api/save_session")
def save_session():
    conn = sqlite3.connect("spycam.db")
    c = conn.cursor()

    count = 0

    for d in detections:
        c.execute("""
            INSERT INTO detections (username, time, x, y, radius, risk)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            session.get("user"),
            d["time"],
            d["x"],
            d["y"],
            d["radius"],
            risk_score
        ))
        count += 1

    conn.commit()
    conn.close()

    return jsonify({
        "status": "saved",
        "count": count
    })
# -----------------------------
# RUN
# -----------------------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)