import os

print("Sender:", os.environ.get("SENDER_EMAIL"))
print("Password:", os.environ.get("APP_PASSWORD"))
print("Receiver:", os.environ.get("RECEIVER_EMAIL"))
print("Threshold:", os.environ.get("THRESHOLD"))
