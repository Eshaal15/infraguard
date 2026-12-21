from flask import Flask, render_template, request, redirect, url_for, jsonify
import os
import requests

app = Flask(__name__)

QUOTES_URL = os.environ.get("QUOTES_URL")


@app.route("/")
def home():
    status = request.args.get("status")
    quote = None
    try:
        response = requests.get(QUOTES_URL, timeout=3)
        response.raise_for_status()
        quote = response.json()
    except (requests.RequestException, ValueError):
        app.logger.warning("Quotes API unavailable, showing fallback message")
    return render_template("index.html", quote=quote, status=status)


@app.route("/add", methods=["POST"])
def add():
    text = request.form.get("text", "").strip()
    author = request.form.get("author", "").strip()
    try:
        response = requests.post(
            QUOTES_URL, json={"text": text, "author": author}, timeout=3
        )
        if response.status_code == 201:
            status = "added"
        elif response.status_code == 400:
            status = "invalid"
        else:
            status = "error"
    except requests.RequestException:
        status = "error"
    return redirect(url_for("home", status=status))


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)