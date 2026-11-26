from flask import Flask
from routes import api
from database import init_db

app = Flask(__name__)

init_db()  # Automatically create database tables if they don't exist

app.register_blueprint(api)


@app.route("/")
def home():
    return "Welcome to CropSentry Backend!"


if __name__ == "__main__":
    app.run(debug=True)