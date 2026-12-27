from flask import Flask, jsonify, request, redirect, render_template

from database import (
    init_db,
    get_url,
    get_all_urls,
    delete_url,
    increment_clicks
)

from shortener import shorten_url

app = Flask(__name__)

init_db()


def serialize_url(record):
    return {
        **record,
        "short_url": f"{request.host_url}{record['short_code']}"
    }


@app.get("/health")
def health():
    return jsonify({"status": "healthy"})

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/api/urls")
def create_short_url():
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or "url" not in data:
        return jsonify({"error": "URL is required"}), 400

    try:
        record = shorten_url(data["url"])
        return jsonify(serialize_url(record)), 201

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@app.get("/api/urls")
def list_urls():
    records = get_all_urls()

    return jsonify([
        serialize_url(record)
        for record in records
    ])


@app.get("/api/urls/<short_code>")
def url_details(short_code):
    record = get_url(short_code)

    if record is None:
        return jsonify({"error": "URL not found"}), 404

    return jsonify(serialize_url(record))


@app.delete("/api/urls/<short_code>")
def remove_url(short_code):
    if not delete_url(short_code):
        return jsonify({"error": "URL not found"}), 404

    return jsonify({"message": "URL deleted successfully"})

@app.get("/<short_code>")
def redirect_url(short_code):
    record = get_url(short_code)

    if record is None:
        return jsonify({"error": "URL not found"}), 404

    increment_clicks(short_code)

    return redirect(record["original_url"], code=302)

if __name__ == "__main__":
    app.run(debug=True)