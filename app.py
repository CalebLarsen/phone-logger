import csv
import os
from datetime import datetime

from flask import Flask, jsonify, request
from werkzeug.utils import secure_filename

app = Flask(__name__)

DATA_DIR = os.environ.get("PHONE_LOGGER_DATA_DIR", "/app/data")
MEAL_DIR = os.path.join(DATA_DIR, "meals")
USAGE_FILE = os.path.join(DATA_DIR, "phone_usage.csv")
HEALTH_FILE = os.path.join(DATA_DIR, "health_metrics.csv")

os.makedirs(MEAL_DIR, exist_ok=True)


def append_to_csv(file_path, header, row):
    file_exists = os.path.isfile(file_path)
    with open(file_path, mode="a", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(header)
        writer.writerow(row)


@app.route("/log", methods=["POST"])
def log_usage():
    try:
        data = request.json
        app_name = data.get("app", "Unknown")
        action = data.get("action", "Unknown")
        timestamp = datetime.now().isoformat()

        append_to_csv(
            USAGE_FILE,
            ["timestamp", "app", "action"],
            [timestamp, app_name, action],
        )
        return jsonify({"status": "success", "logged": app_name}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/health", methods=["POST"])
def log_health():
    try:
        data = request.json
        samples = data if isinstance(data, list) else [data]

        for s in samples:
            metric = s.get("metric")
            value = s.get("value")
            timestamp = s.get("timestamp") or datetime.now().isoformat()
            append_to_csv(
                HEALTH_FILE,
                ["timestamp", "metric", "value"],
                [timestamp, metric, value],
            )

        return jsonify({"status": "success", "count": len(samples)}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/upload-meal", methods=["POST"])
def upload_meal():
    try:
        if "file" not in request.files:
            return jsonify({"error": "No file part"}), 400

        file = request.files["file"]
        if file.filename == "":
            return jsonify({"error": "No selected file"}), 400

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = secure_filename(f"meal_{ts}.jpg")
        file.save(os.path.join(MEAL_DIR, filename))

        return jsonify({"status": "success", "filename": filename}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
