# app.py
from flask import Flask, request, render_template, jsonify
import os
import logging
import smtplib
from email.message import EmailMessage

app = Flask(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# threshold
THRESHOLD = int(os.environ.get("THRESHOLD", 5))
CURRENT_COUNT = 0

# load email settings from environment (names must match your Windows set commands / GitHub secrets)
SENDER = os.environ.get("SENDER_EMAIL")
PASSWORD = os.environ.get("APP_PASSWORD")
RECEIVER = os.environ.get("RECEIVER_EMAIL")

def send_email_alert(count):
    if not (SENDER and PASSWORD and RECEIVER):
        logging.error("Missing email env vars. SENDER=%s, RECEIVER=%s", bool(SENDER), bool(RECEIVER))
        return False

    msg = EmailMessage()
    msg['Subject'] = "People Count Alert!"
    msg['From'] = SENDER
    msg['To'] = RECEIVER
    msg.set_content(f"Alert! People count exceeded threshold.\nCurrent Count: {count}\nThreshold: {THRESHOLD}")

    try:
        # Option A: try SMTP with STARTTLS (port 587)
        server = smtplib.SMTP("smtp.gmail.com", 587, timeout=15)
        server.ehlo()
        server.starttls()
        server.login(SENDER, PASSWORD)
        server.send_message(msg)
        server.quit()
        logging.info("Email sent via STARTTLS to %s", RECEIVER)
        return True
    except Exception as e1:
        logging.warning("STARTTLS failed: %s", e1)
        try:
            # Option B: fallback to SMTP_SSL (port 465)
            server = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=15)
            server.login(SENDER, PASSWORD)
            server.send_message(msg)
            server.quit()
            logging.info("Email sent via SSL to %s", RECEIVER)
            return True
        except Exception as e2:
            logging.exception("Both SMTP methods failed. STARTTLS error: %s; SSL error: %s", e1, e2)
            return False

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/update", methods=["POST"])
def update_count():
    global CURRENT_COUNT
    data = request.json or {}
    count = data.get("count")
    if count is None:
        return jsonify({"status":"error", "message":"no count provided"}), 400

    try:
        count = int(count)
    except:
        return jsonify({"status":"error", "message":"invalid count"}), 400

    CURRENT_COUNT = count
    logging.info("Current count updated: %d", CURRENT_COUNT)

    if CURRENT_COUNT > THRESHOLD:
        logging.info("Threshold exceeded: %d > %d", CURRENT_COUNT, THRESHOLD)
        send_email_alert(CURRENT_COUNT)

    return jsonify({"status":"success", "count": CURRENT_COUNT})

if __name__ == "__main__":
    logging.info("Starting app on port 5000, threshold=%s", THRESHOLD)
    app.run(host="0.0.0.0", port=5000)