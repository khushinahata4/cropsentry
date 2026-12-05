"""Session-scoped API used by the CropSentry web workspace."""

import hmac
import math
import re
import sqlite3
from contextlib import closing

from flask import Blueprint, current_app, jsonify, request, session
from werkzeug.security import check_password_hash, generate_password_hash

from database import get_connection

workspace = Blueprint("workspace", __name__, url_prefix="/api/workspace")


def error(message, status):
    return jsonify(error=message), status


def fields():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def clean(data, field, limit):
    value = data.get(field)
    return value.strip() if isinstance(value, str) and len(value) <= limit else ""


@workspace.before_request
def session_configuration():
    key = current_app.config["WORKSPACE_PROXY_KEY"]
    if key and not hmac.compare_digest(request.headers.get("Authorization", "").encode(), f"Bearer {key}".encode()):
        return error("Unauthorized workspace request.", 401)
    if not current_app.secret_key:
        return error("Workspace sessions are unavailable.", 503)
    if request.method in {"POST", "PATCH"} and (not request.is_json or request.content_length is None or request.content_length > 8192):
        return error("Send a valid JSON request.", 400)
    return None


@workspace.post("/register")
def register():
    data = fields()
    name = clean(data, "name", 120)
    email = clean(data, "email", 254).lower()
    password = data.get("password")
    if not name or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        return error("Enter a name and a valid email address.", 400)
    if not isinstance(password, str) or not 8 <= len(password) <= 128:
        return error("Use a password between 8 and 128 characters.", 400)
    password_hash = generate_password_hash(password)
    try:
        with closing(get_connection()) as connection, connection:
            connection.execute("BEGIN IMMEDIATE")
            if connection.execute("SELECT 1 FROM users WHERE LOWER(email) = ?", (email,)).fetchone():
                return error("That email is already registered.", 409)
            user_id = connection.execute(
                "INSERT INTO users (name, email) VALUES (?, ?)", (name, email)
            ).lastrowid
            connection.execute(
                "INSERT INTO workspace_credentials (user_id, password_hash) VALUES (?, ?)",
                (user_id, password_hash),
            )
    except sqlite3.IntegrityError:
        return error("That email is already registered.", 409)
    session.clear()
    session["farmer_id"] = user_id
    session.permanent = True
    return jsonify(name=name), 201


@workspace.post("/session")
def login():
    data = fields()
    email = clean(data, "email", 254).lower()
    password = data.get("password")
    if not email or not isinstance(password, str) or not 8 <= len(password) <= 128:
        return error("Email or password is incorrect.", 401)
    with closing(get_connection()) as connection:
        row = connection.execute("""
            SELECT users.user_id, users.name, workspace_credentials.password_hash
            FROM users JOIN workspace_credentials USING (user_id)
            WHERE LOWER(users.email) = ?
        """, (email,)).fetchone()
    if not row or not check_password_hash(row[2], password):
        return error("Email or password is incorrect.", 401)
    session.clear()
    session["farmer_id"] = row[0]
    session.permanent = True
    return jsonify(name=row[1])


@workspace.get("/session")
def check_session():
    user_id = session.get("farmer_id")
    if not user_id:
        return error("Sign in to access your workspace.", 401)
    with closing(get_connection()) as connection:
        farmer = connection.execute("SELECT name FROM users WHERE user_id = ?", (user_id,)).fetchone()
    if not farmer:
        session.clear()
        return error("Sign in to access your workspace.", 401)
    return jsonify(name=farmer[0])


@workspace.delete("/session")
def logout():
    session.clear()
    return "", 204


@workspace.get("/farms")
def list_farms():
    user_id = session.get("farmer_id")
    if not user_id:
        return error("Sign in to see your farms.", 401)
    with closing(get_connection()) as connection:
        connection.row_factory = sqlite3.Row
        farmer = connection.execute("SELECT name FROM users WHERE user_id = ?", (user_id,)).fetchone()
        if not farmer:
            session.clear()
            return error("Sign in to see your farms.", 401)
        farm_id = request.args.get("farm", type=int)
        if "farm" in request.args:
            if not farm_id or not (0 < farm_id <= 2**53 - 1):
                return error("Invalid farm.", 400)
            row = connection.execute("""
                SELECT f.farm_id, f.farm_name, f.location, f.area,
                       d.soil_type, d.growing_season, d.intended_use,
                       (SELECT crop_name FROM crops WHERE farm_id = f.farm_id ORDER BY crop_id LIMIT 1) AS crop_name
                FROM farms f LEFT JOIN workspace_farm_details d USING (farm_id)
                WHERE f.farm_id = ? AND f.user_id = ?
            """, (farm_id, user_id)).fetchone()
            return jsonify(dict(row)) if row else error("Farm not found.", 404)

        rows = connection.execute("""
            SELECT farms.farm_id, farms.farm_name, farms.location, farms.area, farms.updated_at,
                   GROUP_CONCAT(crops.crop_name, ', ') AS crops, COUNT(crops.crop_id) AS crop_count
            FROM farms LEFT JOIN crops USING (farm_id)
            WHERE farms.user_id = ?
            GROUP BY farms.farm_id
            ORDER BY COALESCE(farms.updated_at, farms.created_at) DESC, farms.farm_id DESC
        """, (user_id,))
        return jsonify(name=farmer["name"], farms=[dict(row) for row in rows])


@workspace.route("/farms", methods=["POST", "PATCH"])
def save_farm():
    user_id = session.get("farmer_id")
    if not user_id:
        return error("Sign in to save your farm.", 401)
    edit = request.method == "PATCH"
    farm_id = request.args.get("farm", type=int)
    if edit and (not farm_id or not (0 < farm_id <= 2**53 - 1)):
        return error("Invalid farm.", 400)
    data = fields()
    farm, location, crop = [clean(data, field, 150) for field in ("farmName", "location", "cropName")]
    soil, season, use = [clean(data, field, 50) for field in ("soilType", "growingSeason", "intendedUse")]
    area = data.get("area")
    if not farm or not location:
        return error("Enter a farm name and location.", 400)
    if area is not None and (type(area) not in (int, float) or not 0 < area <= 1_000_000 or not math.isfinite(area)):
        return error("Enter a valid farm area in acres, or leave it blank.", 400)

    with closing(get_connection()) as connection, connection:
        if not connection.execute("SELECT 1 FROM users WHERE user_id = ?", (user_id,)).fetchone():
            session.clear()
            return error("Sign in to save your farm.", 401)
        if edit:
            cursor = connection.execute("""
                UPDATE farms SET farm_name = ?, location = ?, area = ?, updated_at = CURRENT_TIMESTAMP
                WHERE farm_id = ? AND user_id = ?
            """, (farm, location, area, farm_id, user_id))
            if not cursor.rowcount:
                return error("Farm not found.", 404)
        else:
            farm_id = connection.execute(
                "INSERT INTO farms (user_id, farm_name, location, area) VALUES (?, ?, ?, ?)",
                (user_id, farm, location, area),
            ).lastrowid

        crop_id = None
        if crop:
            current_crop = connection.execute(
                "SELECT crop_id FROM crops WHERE farm_id = ? ORDER BY crop_id LIMIT 1", (farm_id,)
            ).fetchone() if edit else None
            if current_crop:
                crop_id = current_crop[0]
                connection.execute("UPDATE crops SET crop_name = ? WHERE crop_id = ?", (crop, crop_id))
            else:
                crop_id = connection.execute(
                    "INSERT INTO crops (farm_id, crop_name) VALUES (?, ?)", (farm_id, crop)
                ).lastrowid
        if edit or soil or season or use:
            connection.execute("""
                INSERT INTO workspace_farm_details (farm_id, soil_type, growing_season, intended_use)
                VALUES (?, ?, ?, ?)
                ON CONFLICT (farm_id) DO UPDATE SET
                    soil_type = excluded.soil_type, growing_season = excluded.growing_season,
                    intended_use = excluded.intended_use
            """, (farm_id, soil, season, use))
    return jsonify(farm_id=farm_id, crop_id=crop_id), 200 if edit else 201
