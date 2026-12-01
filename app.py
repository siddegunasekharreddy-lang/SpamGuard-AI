import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from flask import Flask, render_template, request, jsonify, Response
import joblib

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model", "spam_model.joblib")
DB_PATH = os.path.join(BASE_DIR, "spamguard.db")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024  # 16 KB message limit
model = None

def load_model():
    global model
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
    else:
        model = None

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT NOT NULL,
                prediction TEXT NOT NULL,
                confidence REAL NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

def dashboard_stats():
    with get_db() as conn:
        total = conn.execute("SELECT COUNT(*) FROM scans").fetchone()[0]
        spam = conn.execute("SELECT COUNT(*) FROM scans WHERE prediction='spam'").fetchone()[0]
        ham = total - spam
        recent = conn.execute(
            "SELECT id, message, prediction, confidence, created_at FROM scans ORDER BY id DESC LIMIT 8"
        ).fetchall()
    return {"total": total, "spam": spam, "ham": ham, "recent": recent}

@app.route("/")
def index():
    stats = dashboard_stats()
    return render_template("index.html", stats=stats, model_ready=model is not None)

@app.route("/about")
def about():
    return render_template("about.html", model_ready=model is not None)

@app.route("/api/status")
def status():
    stats = dashboard_stats()
    return jsonify({
        "model_ready": model is not None,
        "total": stats["total"],
        "spam": stats["spam"],
        "ham": stats["ham"]
    })

@app.route("/predict", methods=["POST"])
def predict():
    if model is None:
        return jsonify({
            "error": "The ML model has not been trained yet. Run: python train_model.py"
        }), 503

    data = request.get_json(silent=True) or request.form
    message = str(data.get("message", "")).strip()

    if not message:
        return jsonify({"error": "Please enter a message to analyze."}), 400
    if len(message) > 2000:
        return jsonify({"error": "Please keep the message under 2,000 characters."}), 400

    prediction = str(model.predict([message])[0]).lower()
    probabilities = model.predict_proba([message])[0]
    classes = list(model.classes_)
    confidence = float(probabilities[classes.index(prediction)]) * 100

    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO scans (message, prediction, confidence, created_at) VALUES (?, ?, ?, ?)",
            (message, prediction, round(confidence, 2), created_at)
        )
        scan_id = cursor.lastrowid

    return jsonify({
        "id": scan_id,
        "prediction": prediction,
        "label": "Spam detected" if prediction == "spam" else "Likely safe (Ham)",
        "confidence": round(confidence, 2),
        "message": message,
        "created_at": created_at
    })

@app.route("/api/history")
def history():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, message, prediction, confidence, created_at FROM scans ORDER BY id DESC LIMIT 50"
        ).fetchall()
    return jsonify([dict(row) for row in rows])

@app.route("/api/history/clear", methods=["POST"])
def clear_history():
    with get_db() as conn:
        conn.execute("DELETE FROM scans")
    return jsonify({"ok": True, "message": "Scan history cleared."})

@app.route("/api/history/export")
def export_history():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, message, prediction, confidence, created_at FROM scans ORDER BY id DESC"
        ).fetchall()
    def csv_escape(value):
        return '"' + str(value).replace('"', '""') + '"'
    lines = ["id,message,prediction,confidence,created_at"]
    for row in rows:
        lines.append(",".join(csv_escape(row[key]) for key in
                              ["id", "message", "prediction", "confidence", "created_at"]))
    return Response("\n".join(lines), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=spamguard-history.csv"})

@app.errorhandler(413)
def too_large(_error):
    return jsonify({"error": "Request too large. Please use a shorter message."}), 413

load_model()
init_db()

if __name__ == "__main__":
    print("\nSpamGuard AI")
    print("Model ready:", model is not None)
    print("Open http://127.0.0.1:5000 in your browser\n")
    app.run(debug=True)
