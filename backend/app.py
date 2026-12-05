from datetime import timedelta
import os

from flask import Flask, jsonify
from database import init_db
from workspace import workspace

app = Flask(__name__)
production = os.environ.get("CROPSENTRY_WORKSPACE_ONLY") == "1"
session_secret = os.environ.get("CROPSENTRY_SESSION_SECRET")
proxy_key = os.environ.get("CROPSENTRY_WORKSPACE_PROXY_KEY")
secure_cookie = os.environ.get("CROPSENTRY_COOKIE_SECURE", "1") != "0"
if production and (
    not secure_cookie or not session_secret or len(session_secret) < 32 or
    not proxy_key or len(proxy_key) < 32 or proxy_key == session_secret
):
    raise RuntimeError("Production requires secure cookies and distinct session and workspace proxy secrets.")

app.config.update(
    SECRET_KEY=session_secret,
    WORKSPACE_PROXY_KEY=proxy_key,
    SESSION_COOKIE_NAME="cropsentry_session",
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=secure_cookie,
    SESSION_COOKIE_SAMESITE="None" if secure_cookie else "Lax",
    SESSION_COOKIE_PARTITIONED=secure_cookie,
    SESSION_COOKIE_PATH="/api/workspace",
    PERMANENT_SESSION_LIFETIME=timedelta(days=7),
)

init_db()  # Automatically create database tables if they don't exist

if not production:
    from routes import api

    app.register_blueprint(api)
app.register_blueprint(workspace)


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.route("/")
def home():
    return "Welcome to CropSentry Backend!"


if __name__ == "__main__":
    app.run(debug=True)
