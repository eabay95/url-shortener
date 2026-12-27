from flask import Flask, jsonify
from database import init_db

app = Flask(__name__)

init_db()


@app.get("/health")
def health():
    return jsonify({"status": "healthy"})


if __name__ == "__main__":
    app.run(debug=True)