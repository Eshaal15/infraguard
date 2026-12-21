from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException
import os
import psycopg2

app = Flask(__name__)

MAX_TEXT = 500
MAX_AUTHOR = 100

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
        connect_timeout=5,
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
            row = cur.fetchone()
    finally:
        conn.close()
    if row is None:
        return jsonify({"error": "No quotes found."}), 404
    return jsonify({"text": row[0], "author": row[1]})


@app.route("/quote", methods=["POST"])
def add_quote():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be JSON with 'text' and 'author'."}), 400

    text = data.get("text")
    author = data.get("author")
    if (
        not isinstance(text, str)
        or not isinstance(author, str)
        or not text.strip()
        or not author.strip()
    ):
        return jsonify({"error": "text and author are required and must be non-empty strings."}), 400

    text = text.strip()
    author = author.strip()
    if len(text) > MAX_TEXT or len(author) > MAX_AUTHOR:
        return jsonify({
            "error": f"text can be at most {MAX_TEXT} characters and author at most {MAX_AUTHOR}."
        }), 400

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


@app.errorhandler(psycopg2.Error)
def handle_database_error(e):
    app.logger.exception("Database error")
    return jsonify({"error": "Database error. Please try again later."}), 500


@app.errorhandler(HTTPException)
def handle_http_error(e):
    return jsonify({"error": e.description}), e.code


@app.errorhandler(Exception)
def handle_unexpected_error(e):
    app.logger.exception("Unexpected error")
    return jsonify({"error": "Internal server error."}), 500


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)