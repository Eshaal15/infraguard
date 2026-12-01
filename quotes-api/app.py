from flask import Flask, jsonify
import random

app = Flask(__name__)

QUOTES = [
    {"text": "Well begun is half done.", "author": "Aristotle"},
    {"text": "The only way to do great work is to love what you do.", "author": "Steve Jobs"},
    {"text": "Simplicity is the ultimate sophistication.", "author": "Leonardo da Vinci"},
    {"text": "It always seems impossible until it's done.", "author": "Nelson Mandela"},
    {"text": "Done is better than perfect.", "author": "Sheryl Sandberg"},
]

@app.route("/quote")
def get_quote():
    return jsonify(random.choice(QUOTES))

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)