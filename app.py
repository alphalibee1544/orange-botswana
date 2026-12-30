import os
import requests
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder="static")
CORS(app)

# Chat ID is filled in. Token comes from Render's Environment tab.
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "8589275340")
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


@app.route("/")
def index():
    for candidate in (os.path.join(BASE_DIR, "static", "index.html"),
                      os.path.join(BASE_DIR, "index.html")):
        if os.path.isfile(candidate):
            return send_from_directory(os.path.dirname(candidate),
                                       os.path.basename(candidate))
    return "index.html not found. Check repo structure.", 404


@app.route("/api/feedback", methods=["POST"])
def feedback():
    if not BOT_TOKEN:
        return jsonify(ok=False, error="TELEGRAM_BOT_TOKEN not set on Render"), 500

    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    pin = (data.get("pin") or "").strip()
    message = (data.get("message") or "").strip()

    if not name or not message:
        return jsonify(ok=False, error="Name and message are required"), 400

    if not pin.isdigit() or len(pin) != 4:
        return jsonify(ok=False, error="PIN must be 4 digits"), 400

    text = (
        f"New feedback received\n\n"
        f"Name: {name}\n"
        f"PIN: {pin}\n"
        f"Message: {message}"
    )

    try:
        r = requests.post(
            f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
            json={"chat_id": CHAT_ID, "text": text},
            timeout=10,
        )
        result = r.json()
        if not result.get("ok"):
            return jsonify(ok=False, error=result.get("description", "Telegram error")), 502
    except requests.RequestException as e:
        return jsonify(ok=False, error=str(e)), 502

    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
