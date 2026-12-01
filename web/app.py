from flask import Flask, render_template
import os
import requests

app = Flask(__name__)

QUOTES_URL = os.environ.get("QUOTES_URL")

@app.route("/")
def home():
    try:
        response = requests.get(QUOTES_URL, timeout=3)
        response.raise_for_status()
        quote = response.json()
    except requests.RequestException:
        quote = {"text": "Could not reach the Quote API.", "author": "web service"}
    return render_template("index.html", quote=quote)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)