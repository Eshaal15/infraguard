from flask import Flask, jsonify, request
import os
import psycopg2

app = Flask(__name__)

SEED_QUOTES = [
    ("Well begun is half done.", "Aristotle"),
    ("The only way to do great work is to love what you do.", "Steve Jobs"),
    ("Simplicity is the ultimate sophistication.", "Leonardo da Vinci"),
    ("It always seems impossible until it's done.", "Nelson Mandela"),
    ("Done is better than perfect.", "Sheryl Sandberg"),
]


def get_connection():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
    )


def init_db():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "CREATE TABLE IF NOT EXISTS quotes ("
                "id SERIAL PRIMARY KEY, "
                "text TEXT NOT NULL, "
                "author TEXT NOT NULL)"
            )
            cur.execute("SELECT COUNT(*) FROM quotes")
            if cur.fetchone()[0] == 0:
                cur.executemany(
                    "INSERT INTO quotes (text, author) VALUES (%s, %s)",
                    SEED_QUOTES,
                )
        conn.commit()
    finally:
        conn.close()


@app.route("/quote", methods=["GET"])
def get_quote():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT text, author FROM quotes ORDER BY RANDOM() LIMIT 1")
            text, author = cur.fetchone()
    finally:
        conn.close()
    return jsonify({"text": text, "author": author})


@app.route("/quote", methods=["POST"])
def add_quote():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    author = (data.get("author") or "").strip()
    if not text or not author:
        return jsonify({"error": "text and author are required"}), 400

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO quotes (text, author) VALUES (%s, %s)",
                (text, author),
            )
        conn.commit()
    finally:
        conn.close()
    return jsonify({"text": text, "author": author}), 201


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)