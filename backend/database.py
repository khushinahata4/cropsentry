
import os
import sqlite3
from pathlib import Path

# Database file location
DB_PATH = Path(os.environ.get("CROPSENTRY_DB_PATH") or Path(__file__).with_name("cropsentry.db"))


# Connect to database
def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# Create database tables
def init_db():

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("BEGIN IMMEDIATE")

    # 1. Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 2. Farms table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS farms (
            farm_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            farm_name TEXT NOT NULL,
            location TEXT NOT NULL,
            area REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    if not any(column[1] == "updated_at" for column in cursor.execute("PRAGMA table_info(farms)")):
        cursor.execute("ALTER TABLE farms ADD COLUMN updated_at TEXT")

    # 3. Crops table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS crops (
            crop_id INTEGER PRIMARY KEY AUTOINCREMENT,
            farm_id INTEGER NOT NULL,
            crop_name TEXT NOT NULL,
            variety TEXT,
            planting_date TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (farm_id) REFERENCES farms(farm_id)
        )
    """)

    # 4. Crop observations table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS observations (
            observation_id INTEGER PRIMARY KEY AUTOINCREMENT,
            crop_id INTEGER NOT NULL,
            observation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            crop_condition TEXT,
            notes TEXT,
            image_path TEXT,
            FOREIGN KEY (crop_id) REFERENCES crops(crop_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS workspace_credentials (
            user_id INTEGER PRIMARY KEY REFERENCES users(user_id) ON DELETE CASCADE,
            password_hash TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS workspace_farm_details (
            farm_id INTEGER PRIMARY KEY REFERENCES farms(farm_id) ON DELETE CASCADE,
            soil_type TEXT NOT NULL,
            growing_season TEXT NOT NULL,
            intended_use TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()

    print("CropSentry database created successfully!")


# Run database initialization
if __name__ == "__main__":
    init_db()
