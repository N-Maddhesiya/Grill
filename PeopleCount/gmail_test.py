import smtplib, os

email = os.getenv("SENDER_EMAIL")
password = os.getenv("APP_PASSWORD")

server = smtplib.SMTP("smtp.gmail.com", 587)
server.starttls()

try:
    server.login(email, password)
    print("Login successful!")
except Exception as e:
    print("Login failed:", e)
