from datetime import datetime
import json
from pathlib import Path
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
RESPONSE_FILE = Path(__file__).resolve().parent / "responses.json"


def load_responses():
    if not RESPONSE_FILE.exists():
        return []
    try:
        with RESPONSE_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_response(choice: str, mad_clicks: int = 0):
    records = load_responses()
    entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "choice": choice,
        "mad_clicks": mad_clicks,
    }
    records.append(entry)
    with RESPONSE_FILE.open("w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/response", methods=["POST"])
def record_response():
    payload = request.get_json(silent=True) or {}
    choice = str(payload.get("choice", "")).strip()
    mad_clicks = int(payload.get("mad_clicks", 0) or 0)

    if choice not in {"forgiven", "still_mad"}:
        return jsonify({"error": "Invalid choice"}), 400

    save_response(choice=choice, mad_clicks=mad_clicks)
    return jsonify({"status": "saved", "choice": choice})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)