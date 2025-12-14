from flask import Flask, request, jsonify
from functools import wraps
import secrets

app = Flask(__name__)

# Credenciales estáticas (proyecto)
VALID_USERNAME = "admin"
VALID_PASSWORD = "secret"

# Token simple (pero no trivial) generado al arrancar
ACCESS_TOKEN = secrets.token_urlsafe(32)

# "Persistencia" en memoria
locations = []
next_id = 1


def require_auth(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return jsonify({"error": "Missing or invalid Authorization header"}), 401

        token = auth.split(" ", 1)[1].strip()
        if token != ACCESS_TOKEN:
            return jsonify({"error": "Invalid token"}), 401

        return f(*args, **kwargs)

    return wrapper


@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "API Geo-Climática segura activa"}), 200


@app.route("/login", methods=["POST"])
def login():
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400

    data = request.get_json(silent=True) or {}
    username = str(data.get("username", "")).strip()
    password = str(data.get("password", "")).strip()

    if username == VALID_USERNAME and password == VALID_PASSWORD:
        return jsonify({"token": ACCESS_TOKEN}), 200

    return jsonify({"error": "Unauthorized"}), 401


@app.route("/locations", methods=["GET"])
@require_auth
def get_locations():
    return jsonify({"locations": locations}), 200


@app.route("/locations", methods=["POST"])
@require_auth
def add_location():
    global next_id

    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400

    data = request.get_json(silent=True) or {}
    city = data.get("city", "")

    if not isinstance(city, str):
        return jsonify({"error": "City must be a string"}), 400

    city = city.strip()

    # Validación de entrada (seguridad)
    if not city:
        return jsonify({"error": "City cannot be empty"}), 400
    if len(city) > 50:
        return jsonify({"error": "City is too long (max 50 chars)"}), 400

    new_loc = {"id": next_id, "city": city}
    locations.append(new_loc)
    next_id += 1

    return jsonify({"location": new_loc}), 201


@app.route("/locations/<int:location_id>", methods=["DELETE"])
@require_auth
def delete_location(location_id):
    global locations

    for loc in locations:
        if loc["id"] == location_id:
            locations = [x for x in locations if x["id"] != location_id]
            return jsonify({"result": True}), 200

    return jsonify({"error": "Not found"}), 404


if __name__ == "__main__":
    # debug=False para evitar filtración de información sensible
    app.run(host="127.0.0.1", port=5000, debug=False)
