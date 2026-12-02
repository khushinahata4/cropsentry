from io import BytesIO
from flask import Blueprint, request, jsonify, send_file
from database import get_connection
from ai_service import generate_advice

import uuid
from pathlib import Path
from werkzeug.utils import secure_filename
from PIL import Image

# Create API blueprint
api = Blueprint("api", __name__)
# Image upload configuration

UPLOAD_FOLDER = Path(__file__).parent / "uploads"

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png"}

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


# API 1: Register a farmer
@api.route("/api/users", methods=["POST"])
def register_user():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "JSON data is required"}), 400

    name = data.get("name")
    email = data.get("email")
    phone = data.get("phone")

    if not name or not email:
        return jsonify({
            "error": "Name and email are required"
        }), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO users (name, email, phone)
            VALUES (?, ?, ?)
        """, (name, email, phone))

        connection.commit()

        user_id = cursor.lastrowid

        return jsonify({
            "message": "Farmer registered successfully!",
            "user_id": user_id
        }), 201

    except Exception as error:
        connection.rollback()

        return jsonify({
            "error": str(error)
        }), 400

    finally:
        connection.close()


# API 2: Get all registered farmers
@api.route("/api/users", methods=["GET"])
def get_users():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT user_id, name, email, phone
        FROM users
    """)

    users = cursor.fetchall()
    connection.close()

    result = []

    for user in users:
        result.append({
            "user_id": user[0],
            "name": user[1],
            "email": user[2],
            "phone": user[3]
        })

    return jsonify(result), 200


# API 3: Add a new farm
@api.route("/api/farms", methods=["POST"])
def add_farm():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "JSON data is required"}), 400

    user_id = data.get("user_id")
    farm_name = data.get("farm_name")
    location = data.get("location")
    area = data.get("area")

    if not user_id or not farm_name or not location:
        return jsonify({
            "error": "User ID, farm name and location are required"
        }), 400

    try:
        if area is not None:
            area = float(area)

            if area <= 0:
                return jsonify({
                    "error": "Area must be positive"
                }), 400

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO farms (user_id, farm_name, location, area)
            VALUES (?, ?, ?, ?)
        """, (user_id, farm_name, location, area))

        connection.commit()
        farm_id = cursor.lastrowid
        connection.close()

        return jsonify({
            "message": "Farm added successfully!",
            "farm_id": farm_id
        }), 201

    except (ValueError, TypeError):
        return jsonify({"error": "Invalid farm area"}), 400

    except Exception as error:
        if 'connection' in locals():
            connection.rollback()
            connection.close()

        return jsonify({"error": str(error)}), 400


# API 4: Get all farms
@api.route("/api/farms", methods=["GET"])
def get_farms():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT farm_id, user_id, farm_name, location, area
        FROM farms
    """)

    farms = cursor.fetchall()
    connection.close()

    result = []

    for farm in farms:
        result.append({
            "farm_id": farm[0],
            "user_id": farm[1],
            "farm_name": farm[2],
            "location": farm[3],
            "area": farm[4]
        })

    return jsonify(result), 200


# API 5: Add a new crop
@api.route("/api/crops", methods=["POST"])
def add_crop():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "JSON data is required"}), 400

    farm_id = data.get("farm_id")
    crop_name = data.get("crop_name")
    variety = data.get("variety")
    planting_date = data.get("planting_date")

    if not farm_id or not crop_name:
        return jsonify({
            "error": "Farm ID and crop name are required"
        }), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT farm_id FROM farms WHERE farm_id = ?",
            (farm_id,)
        )

        if cursor.fetchone() is None:
            return jsonify({"error": "Farm not found"}), 404

        cursor.execute("""
            INSERT INTO crops
            (farm_id, crop_name, variety, planting_date)
            VALUES (?, ?, ?, ?)
        """, (farm_id, crop_name, variety, planting_date))

        connection.commit()

        crop_id = cursor.lastrowid

        return jsonify({
            "message": "Crop added successfully!",
            "crop_id": crop_id
        }), 201

    except Exception as error:
        connection.rollback()

        return jsonify({"error": str(error)}), 400

    finally:
        connection.close()


# API 6: Get all crops
@api.route("/api/crops", methods=["GET"])
def get_crops():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT crop_id, farm_id, crop_name, variety, planting_date
        FROM crops
    """)

    crops = cursor.fetchall()
    connection.close()

    result = []

    for crop in crops:
        result.append({
            "crop_id": crop[0],
            "farm_id": crop[1],
            "crop_name": crop[2],
            "variety": crop[3],
            "planting_date": crop[4]
        })

    return jsonify(result), 200


# API 7: Add crop observation
@api.route("/api/observations", methods=["POST"])
def add_observation():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "JSON data is required"}), 400

    crop_id = data.get("crop_id")
    crop_condition = data.get("crop_condition")
    notes = data.get("notes")
    image_path = data.get("image_path")

    if not crop_id or not crop_condition:
        return jsonify({
            "error": "Crop ID and crop condition are required"
        }), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT crop_id FROM crops WHERE crop_id = ?",
            (crop_id,)
        )

        if cursor.fetchone() is None:
            return jsonify({"error": "Crop not found"}), 404

        cursor.execute("""
            INSERT INTO observations
            (crop_id, crop_condition, notes, image_path)
            VALUES (?, ?, ?, ?)
        """, (crop_id, crop_condition, notes, image_path))

        connection.commit()

        observation_id = cursor.lastrowid

        return jsonify({
            "message": "Crop observation added successfully!",
            "observation_id": observation_id
        }), 201

    except Exception as error:
        connection.rollback()

        return jsonify({"error": str(error)}), 400

    finally:
        connection.close()


# API 8: Get all crop observations
@api.route("/api/observations", methods=["GET"])
def get_observations():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT observation_id, crop_id, observation_date,
               crop_condition, notes, image_path
        FROM observations
    """)

    observations = cursor.fetchall()
    connection.close()

    result = []

    for observation in observations:

        image_path = observation[5]

        # Create image viewing URL if image exists
        if image_path:
            filename = Path(image_path).name
            image_url = f"/api/uploads/{filename}"
        else:
            image_url = None

        result.append({
            "observation_id": observation[0],
            "crop_id": observation[1],
            "observation_date": observation[2],
            "crop_condition": observation[3],
            "notes": observation[4],
            "image_path": image_path,
            "image_url": image_url
        })

    return jsonify(result), 200

# API 9: Update farmer details
@api.route("/api/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "JSON data is required"}), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT name, email, phone FROM users WHERE user_id = ?",
            (user_id,)
        )

        user = cursor.fetchone()

        if user is None:
            return jsonify({"error": "Farmer not found"}), 404

        name = data.get("name", user[0])
        email = data.get("email", user[1])
        phone = data.get("phone", user[2])

        if not name or not email:
            return jsonify({
                "error": "Name and email are required"
            }), 400

        cursor.execute("""
            UPDATE users
            SET name = ?, email = ?, phone = ?
            WHERE user_id = ?
        """, (name, email, phone, user_id))

        connection.commit()

        return jsonify({
            "message": "Farmer updated successfully!"
        }), 200

    except Exception as error:
        connection.rollback()

        return jsonify({"error": str(error)}), 400

    finally:
        connection.close()


# API 10: Update farm details
@api.route("/api/farms/<int:farm_id>", methods=["PUT"])
def update_farm(farm_id):

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "JSON data is required"}), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT farm_name, location, area
            FROM farms WHERE farm_id = ?
        """, (farm_id,))

        farm = cursor.fetchone()

        if farm is None:
            return jsonify({"error": "Farm not found"}), 404

        farm_name = data.get("farm_name", farm[0])
        location = data.get("location", farm[1])
        area = data.get("area", farm[2])

        if not farm_name or not location:
            return jsonify({
                "error": "Farm name and location are required"
            }), 400

        if area is not None:
            area = float(area)

            if area <= 0:
                return jsonify({
                    "error": "Area must be positive"
                }), 400

        cursor.execute("""
            UPDATE farms
            SET farm_name = ?, location = ?, area = ?
            WHERE farm_id = ?
        """, (farm_name, location, area, farm_id))

        connection.commit()

        return jsonify({
            "message": "Farm updated successfully!"
        }), 200

    except (ValueError, TypeError):
        connection.rollback()

        return jsonify({"error": "Invalid farm area"}), 400

    except Exception as error:
        connection.rollback()

        return jsonify({"error": str(error)}), 400

    finally:
        connection.close()


# API 11: Update crop details
@api.route("/api/crops/<int:crop_id>", methods=["PUT"])
def update_crop(crop_id):

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "JSON data is required"}), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT crop_name, variety, planting_date
            FROM crops WHERE crop_id = ?
        """, (crop_id,))

        crop = cursor.fetchone()

        if crop is None:
            return jsonify({"error": "Crop not found"}), 404

        crop_name = data.get("crop_name", crop[0])
        variety = data.get("variety", crop[1])
        planting_date = data.get("planting_date", crop[2])

        if not crop_name:
            return jsonify({
                "error": "Crop name is required"
            }), 400

        cursor.execute("""
            UPDATE crops
            SET crop_name = ?, variety = ?, planting_date = ?
            WHERE crop_id = ?
        """, (crop_name, variety, planting_date, crop_id))

        connection.commit()

        return jsonify({
            "message": "Crop updated successfully!"
        }), 200

    except Exception as error:
        connection.rollback()

        return jsonify({"error": str(error)}), 400

    finally:
        connection.close()


# API 12: Delete a farmer
@api.route("/api/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT user_id FROM users WHERE user_id = ?",
            (user_id,)
        )

        user = cursor.fetchone()

        if user is None:
            return jsonify({"error": "User not found"}), 404

        cursor.execute(
            "SELECT farm_id FROM farms WHERE user_id = ?",
            (user_id,)
        )

        farms = cursor.fetchall()

        if farms:
            return jsonify({
                "error": "Cannot delete user. Delete their farms first."
            }), 409

        cursor.execute(
            "DELETE FROM users WHERE user_id = ?",
            (user_id,)
        )

        connection.commit()

        return jsonify({
            "message": "User deleted successfully"
        }), 200

    except Exception as error:
        connection.rollback()

        return jsonify({"error": str(error)}), 500

    finally:
        connection.close()


# API 13: Delete a farm
@api.route("/api/farms/<int:farm_id>", methods=["DELETE"])
def delete_farm(farm_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT farm_id FROM farms WHERE farm_id = ?",
            (farm_id,)
        )

        farm = cursor.fetchone()

        if farm is None:
            return jsonify({"error": "Farm not found"}), 404

        cursor.execute(
            "SELECT crop_id FROM crops WHERE farm_id = ?",
            (farm_id,)
        )

        crops = cursor.fetchall()

        if crops:
            return jsonify({
                "error": "Cannot delete farm. Delete its crops first."
            }), 409

        cursor.execute(
            "DELETE FROM farms WHERE farm_id = ?",
            (farm_id,)
        )

        connection.commit()

        return jsonify({
            "message": "Farm deleted successfully"
        }), 200

    except Exception as error:
        connection.rollback()

        return jsonify({"error": str(error)}), 500

    finally:
        connection.close()


# API 14: Delete a crop
@api.route("/api/crops/<int:crop_id>", methods=["DELETE"])
def delete_crop(crop_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT crop_id FROM crops WHERE crop_id = ?",
            (crop_id,)
        )

        crop = cursor.fetchone()

        if crop is None:
            return jsonify({"error": "Crop not found"}), 404

        # Delete observations connected to this crop first
        cursor.execute(
            "DELETE FROM observations WHERE crop_id = ?",
            (crop_id,)
        )

        # Delete the crop
        cursor.execute(
            "DELETE FROM crops WHERE crop_id = ?",
            (crop_id,)
        )

        connection.commit()

        return jsonify({
            "message": "Crop and its observations deleted successfully"
        }), 200

    except Exception as error:
        connection.rollback()

        return jsonify({"error": str(error)}), 500

    finally:
        connection.close()

# API 15: Upload crop image
@api.route("/api/upload-image", methods=["POST"])
def upload_image():

    # Check whether an image was sent
    if "image" not in request.files:
        return jsonify({"error": "No image file provided"}), 400

    uploaded_file = request.files["image"]

    if uploaded_file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    # Check file extension
    filename = secure_filename(uploaded_file.filename)

    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if extension not in ALLOWED_EXTENSIONS:
        return jsonify({
            "error": "Only JPG, JPEG and PNG images are allowed"
        }), 400

    # Read file and check its size
    image_data = uploaded_file.read(MAX_FILE_SIZE + 1)

    if len(image_data) > MAX_FILE_SIZE:
        return jsonify({
            "error": "Image size must be less than 5 MB"
        }), 400

    # Validate actual image content
    try:
        image = Image.open(BytesIO(image_data))
        image.verify()

    except Exception:
        return jsonify({
            "error": "Uploaded file is not a valid image"
        }), 400

    # Determine actual image format
    image = Image.open(BytesIO(image_data))

    actual_format = image.format

    if actual_format not in ["JPEG", "PNG"]:
        return jsonify({
            "error": "Only JPEG and PNG images are supported"
        }), 400

    # Create a unique filename
    if actual_format == "JPEG":
        file_extension = ".jpg"
    else:
        file_extension = ".png"

    unique_filename = str(uuid.uuid4()) + file_extension

    # Create uploads folder if it doesn't exist
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

    # Save image
    image_path = UPLOAD_FOLDER / unique_filename

    image_path.write_bytes(image_data)

    # Return image information
    return jsonify({
        "message": "Image uploaded successfully!",
        "filename": unique_filename,
        "image_path": str(image_path),
        "size_bytes": len(image_data)
    }), 201
# API 16: View uploaded image
@api.route("/api/uploads/<filename>", methods=["GET"])
def view_uploaded_image(filename):

    image_path = UPLOAD_FOLDER / filename

    if not image_path.exists():
        return jsonify({"error": "Image not found"}), 404

    return send_file(image_path)
# API 17: Get observations for a specific crop
@api.route("/api/crops/<int:crop_id>/observations", methods=["GET"])
def get_crop_observations(crop_id):

    connection = get_connection()
    cursor = connection.cursor()

    # Check whether crop exists
    cursor.execute(
        "SELECT crop_id FROM crops WHERE crop_id = ?",
        (crop_id,)
    )

    if cursor.fetchone() is None:
        connection.close()
        return jsonify({"error": "Crop not found"}), 404

    # Fetch observations for this crop
    cursor.execute("""
        SELECT observation_id, crop_id, observation_date,
               crop_condition, notes, image_path
        FROM observations
        WHERE crop_id = ?
        ORDER BY observation_date DESC
    """, (crop_id,))

    observations = cursor.fetchall()
    connection.close()

    result = []

    for observation in observations:

        image_path = observation[5]

        if image_path:
            filename = Path(image_path).name
            image_url = f"/api/uploads/{filename}"
        else:
            image_url = None

        result.append({
            "observation_id": observation[0],
            "crop_id": observation[1],
            "observation_date": observation[2],
            "crop_condition": observation[3],
            "notes": observation[4],
            "image_path": image_path,
            "image_url": image_url
        })

    return jsonify(result), 200
# API 18: Update crop observation
@api.route("/api/observations/<int:observation_id>", methods=["PUT"])
def update_observation(observation_id):

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "JSON data is required"}), 400

    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Check whether observation exists
        cursor.execute("""
            SELECT crop_condition, notes, image_path
            FROM observations
            WHERE observation_id = ?
        """, (observation_id,))

        observation = cursor.fetchone()

        if observation is None:
            return jsonify({"error": "Observation not found"}), 404

        # Preserve existing values if fields are not provided
        crop_condition = data.get("crop_condition", observation[0])
        notes = data.get("notes", observation[1])
        image_path = data.get("image_path", observation[2])

        if not crop_condition:
            return jsonify({
                "error": "Crop condition is required"
            }), 400

        # Update observation
        cursor.execute("""
            UPDATE observations
            SET crop_condition = ?,
                notes = ?,
                image_path = ?
            WHERE observation_id = ?
        """, (crop_condition, notes, image_path, observation_id))

        connection.commit()

        return jsonify({
            "message": "Crop observation updated successfully!",
            "observation_id": observation_id
        }), 200

    except Exception as error:
        connection.rollback()
        return jsonify({"error": str(error)}), 400

    finally:
        connection.close()
        # API 19: Delete crop observation
@api.route("/api/observations/<int:observation_id>", methods=["DELETE"])
def delete_observation(observation_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT observation_id FROM observations WHERE observation_id = ?",
            (observation_id,)
        )

        if cursor.fetchone() is None:
            return jsonify({"error": "Observation not found"}), 404

        cursor.execute(
            "DELETE FROM observations WHERE observation_id = ?",
            (observation_id,)
        )

        connection.commit()

        return jsonify({
            "message": "Crop observation deleted successfully!",
            "observation_id": observation_id
        }), 200

    except Exception as error:
        connection.rollback()
        return jsonify({"error": str(error)}), 400

    finally:
        connection.close()
        # API 20: Get a single crop observation
@api.route("/api/observations/<int:observation_id>", methods=["GET"])
def get_single_observation(observation_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT observation_id, crop_id, observation_date,
               crop_condition, notes, image_path
        FROM observations
        WHERE observation_id = ?
    """, (observation_id,))

    observation = cursor.fetchone()
    connection.close()

    if observation is None:
        return jsonify({"error": "Observation not found"}), 404

    image_path = observation[5]

    if image_path:
        filename = Path(image_path).name
        image_url = f"/api/uploads/{filename}"
    else:
        image_url = None

    result = {
        "observation_id": observation[0],
        "crop_id": observation[1],
        "observation_date": observation[2],
        "crop_condition": observation[3],
        "notes": observation[4],
        "image_path": image_path,
        "image_url": image_url
    }

    return jsonify(result), 200
# API 21: Get crops for a specific farm
@api.route("/api/farms/<int:farm_id>/crops", methods=["GET"])
def get_farm_crops(farm_id):

    connection = get_connection()
    cursor = connection.cursor()

    # Check whether farm exists
    cursor.execute(
        "SELECT farm_id FROM farms WHERE farm_id = ?",
        (farm_id,)
    )

    if cursor.fetchone() is None:
        connection.close()
        return jsonify({"error": "Farm not found"}), 404

    # Get crops belonging to this farm
    cursor.execute("""
        SELECT crop_id, crop_name, farm_id, planting_date, variety
        FROM crops
        WHERE farm_id = ?
    """, (farm_id,))

    crops = cursor.fetchall()
    connection.close()

    result = []

    for crop in crops:
        result.append({
            "crop_id": crop[0],
            "crop_name": crop[1],
            "farm_id": crop[2],
            "planting_date": crop[3],
            "variety": crop[4]
        })

    return jsonify(result), 200
# API 22: Get a single crop
@api.route("/api/crops/<int:crop_id>", methods=["GET"])
def get_single_crop(crop_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT crop_id, crop_name, farm_id, planting_date, variety
        FROM crops
        WHERE crop_id = ?
    """, (crop_id,))

    crop = cursor.fetchone()
    connection.close()

    if crop is None:
        return jsonify({"error": "Crop not found"}), 404

    result = {
        "crop_id": crop[0],
        "crop_name": crop[1],
        "farm_id": crop[2],
        "planting_date": crop[3],
        "variety": crop[4]
    }

    return jsonify(result), 200
# API 23: Get a single farm
@api.route("/api/farms/<int:farm_id>", methods=["GET"])
def get_single_farm(farm_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT farm_id, user_id, farm_name, location, area
        FROM farms
        WHERE farm_id = ?
    """, (farm_id,))

    farm = cursor.fetchone()
    connection.close()

    if farm is None:
        return jsonify({"error": "Farm not found"}), 404

    result = {
        "farm_id": farm[0],
        "user_id": farm[1],
        "farm_name": farm[2],
        "location": farm[3],
        "area": farm[4]
    }

    return jsonify(result), 200
# API 24: Get a single farmer
@api.route("/api/users/<int:user_id>", methods=["GET"])
def get_single_user(user_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT user_id, name, email, phone
        FROM users
        WHERE user_id = ?
    """, (user_id,))

    user = cursor.fetchone()
    connection.close()

    if user is None:
        return jsonify({"error": "User not found"}), 404

    result = {
        "user_id": user[0],
        "name": user[1],
        "email": user[2],
        "phone": user[3]
    }

    return jsonify(result), 200
# API 25: Get farms belonging to a specific farmer
@api.route("/api/users/<int:user_id>/farms", methods=["GET"])
def get_user_farms(user_id):

    connection = get_connection()
    cursor = connection.cursor()

    # Check whether farmer exists
    cursor.execute(
        "SELECT user_id FROM users WHERE user_id = ?",
        (user_id,)
    )

    if cursor.fetchone() is None:
        connection.close()
        return jsonify({"error": "User not found"}), 404

    # Fetch farms belonging to this farmer
    cursor.execute("""
        SELECT farm_id, user_id, farm_name, location, area
        FROM farms
        WHERE user_id = ?
    """, (user_id,))

    farms = cursor.fetchall()
    connection.close()

    result = []

    for farm in farms:
        result.append({
            "farm_id": farm[0],
            "user_id": farm[1],
            "farm_name": farm[2],
            "location": farm[3],
            "area": farm[4]
        })

    return jsonify(result), 200
# API 26: Get observations for a specific farm
@api.route("/api/farms/<int:farm_id>/observations", methods=["GET"])
def get_farm_observations(farm_id):

    connection = get_connection()
    cursor = connection.cursor()

    # Check whether farm exists
    cursor.execute(
        "SELECT farm_id FROM farms WHERE farm_id = ?",
        (farm_id,)
    )

    if cursor.fetchone() is None:
        connection.close()
        return jsonify({"error": "Farm not found"}), 404

    # Get observations for all crops in this farm
    cursor.execute("""
        SELECT o.observation_id, o.crop_id, o.observation_date,
               o.crop_condition, o.notes, o.image_path
        FROM observations o
        JOIN crops c ON o.crop_id = c.crop_id
        WHERE c.farm_id = ?
        ORDER BY o.observation_date DESC
    """, (farm_id,))

    observations = cursor.fetchall()
    connection.close()

    result = []

    for observation in observations:

        image_path = observation[5]

        if image_path:
            filename = Path(image_path).name
            image_url = f"/api/uploads/{filename}"
        else:
            image_url = None

        result.append({
            "observation_id": observation[0],
            "crop_id": observation[1],
            "observation_date": observation[2],
            "crop_condition": observation[3],
            "notes": observation[4],
            "image_path": image_path,
            "image_url": image_url
        })

    return jsonify(result), 200
# API 27: Get all crops belonging to a farmer
@api.route("/api/users/<int:user_id>/crops", methods=["GET"])
def get_user_crops(user_id):

    connection = get_connection()
    cursor = connection.cursor()

    # Check whether farmer exists
    cursor.execute(
        "SELECT user_id FROM users WHERE user_id = ?",
        (user_id,)
    )

    if cursor.fetchone() is None:
        connection.close()
        return jsonify({"error": "User not found"}), 404

    # Fetch crops from all farms belonging to the farmer
    cursor.execute("""
        SELECT c.crop_id, c.crop_name, c.farm_id,
               c.planting_date, c.variety
        FROM crops c
        JOIN farms f ON c.farm_id = f.farm_id
        WHERE f.user_id = ?
    """, (user_id,))

    crops = cursor.fetchall()
    connection.close()

    result = []

    for crop in crops:
        result.append({
            "crop_id": crop[0],
            "crop_name": crop[1],
            "farm_id": crop[2],
            "planting_date": crop[3],
            "variety": crop[4]
        })

    return jsonify(result), 200
# API 28: Get all observations belonging to a farmer
@api.route("/api/users/<int:user_id>/observations", methods=["GET"])
def get_user_observations(user_id):

    connection = get_connection()
    cursor = connection.cursor()

    # Check whether farmer exists
    cursor.execute(
        "SELECT user_id FROM users WHERE user_id = ?",
        (user_id,)
    )

    if cursor.fetchone() is None:
        connection.close()
        return jsonify({"error": "User not found"}), 404

    # Fetch observations belonging to the farmer
    cursor.execute("""
        SELECT o.observation_id, o.crop_id, o.observation_date,
               o.crop_condition, o.notes, o.image_path
        FROM observations o
        JOIN crops c ON o.crop_id = c.crop_id
        JOIN farms f ON c.farm_id = f.farm_id
        WHERE f.user_id = ?
        ORDER BY o.observation_date DESC
    """, (user_id,))

    observations = cursor.fetchall()
    connection.close()

    result = []

    for observation in observations:

        image_path = observation[5]

        if image_path:
            filename = Path(image_path).name
            image_url = f"/api/uploads/{filename}"
        else:
            image_url = None

        result.append({
            "observation_id": observation[0],
            "crop_id": observation[1],
            "observation_date": observation[2],
            "crop_condition": observation[3],
            "notes": observation[4],
            "image_path": image_path,
            "image_url": image_url
        })

    return jsonify(result), 200

# API 29: Track crop recovery by comparing the latest two observations
@api.route("/api/crops/<int:crop_id>/recovery", methods=["GET"])
def get_crop_recovery(crop_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Check whether the crop exists
        cursor.execute(
            "SELECT crop_id FROM crops WHERE crop_id = ?",
            (crop_id,)
        )

        if cursor.fetchone() is None:
            return jsonify({"error": "Crop not found"}), 404

        # Get the latest two observations
        cursor.execute("""
            SELECT observation_id, observation_date,
                   crop_condition, notes
            FROM observations
            WHERE crop_id = ?
            ORDER BY observation_date DESC, observation_id DESC
            LIMIT 2
        """, (crop_id,))

        observations = cursor.fetchall()

        # Check whether enough observations are available
        if len(observations) < 2:
            return jsonify({
                "crop_id": crop_id,
                "trend": "insufficient_data",
                "message": "At least two observations are required to track crop recovery."
            }), 200

        latest = observations[0]
        previous = observations[1]

        # Severity levels for supported crop conditions
        severity = {
            "healthy": 0,
            "mild": 1,
            "moderate": 2,
            "severe": 3
        }

        latest_condition = (latest[2] or "").strip().lower()
        previous_condition = (previous[2] or "").strip().lower()

        # Compare only recognized conditions
        if (latest_condition not in severity or
                previous_condition not in severity):

            trend = "unknown"
            message = "Crop recovery trend cannot be determined from these condition labels."

        elif severity[latest_condition] > severity[previous_condition]:
            trend = "worsening"
            message = "Crop condition has worsened compared with the previous observation."

        elif severity[latest_condition] < severity[previous_condition]:
            trend = "improving"
            message = "Crop condition has improved compared with the previous observation."

        else:
            trend = "unchanged"
            message = "Crop condition has remained unchanged."

        return jsonify({
            "crop_id": crop_id,
            "trend": trend,
            "message": message,
            "latest_observation": {
                "observation_id": latest[0],
                "observation_date": latest[1],
                "crop_condition": latest[2],
                "notes": latest[3]
            },
            "previous_observation": {
                "observation_id": previous[0],
                "observation_date": previous[1],
                "crop_condition": previous[2],
                "notes": previous[3]
            }
        }), 200

    finally:
        connection.close()

# API 30: Calculate overall farm health score
@api.route("/api/farms/<int:farm_id>/health-score", methods=["GET"])
def get_farm_health_score(farm_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Check whether the farm exists
        cursor.execute("""
            SELECT farm_id, farm_name
            FROM farms
            WHERE farm_id = ?
        """, (farm_id,))

        farm = cursor.fetchone()

        if farm is None:
            return jsonify({"error": "Farm not found"}), 404

        # Get all crops belonging to this farm
        cursor.execute("""
            SELECT crop_id, crop_name
            FROM crops
            WHERE farm_id = ?
        """, (farm_id,))

        crops = cursor.fetchall()

        # Health score assigned to each crop condition
        health_points = {
            "healthy": 100,
            "mild": 70,
            "moderate": 40,
            "severe": 10
        }

        counts = {
            "healthy": 0,
            "mild": 0,
            "moderate": 0,
            "severe": 0
        }

        crop_details = []
        total_points = 0
        assessed_crops = 0
        crops_without_observations = 0
        crops_with_unknown_condition = 0

        # Check the latest observation of every crop
        for crop in crops:

            cursor.execute("""
                SELECT observation_id, observation_date,
                       crop_condition
                FROM observations
                WHERE crop_id = ?
                ORDER BY observation_date DESC,
                         observation_id DESC
                LIMIT 1
            """, (crop[0],))

            observation = cursor.fetchone()

            if observation is None:
                crops_without_observations += 1

                crop_details.append({
                    "crop_id": crop[0],
                    "crop_name": crop[1],
                    "condition": "No observations",
                    "health_score": None
                })

                continue

            condition = (observation[2] or "").strip().lower()

            if condition not in health_points:
                crops_with_unknown_condition += 1

                crop_details.append({
                    "crop_id": crop[0],
                    "crop_name": crop[1],
                    "condition": observation[2],
                    "health_score": None
                })

                continue

            score = health_points[condition]

            counts[condition] += 1
            total_points += score
            assessed_crops += 1

            crop_details.append({
                "crop_id": crop[0],
                "crop_name": crop[1],
                "condition": observation[2],
                "health_score": score,
                "observation_date": observation[1]
            })

        # Calculate overall farm health score
        if assessed_crops == 0:
            farm_score = None
            health_status = "insufficient_data"

        else:
            farm_score = round(total_points / assessed_crops, 2)

            if farm_score >= 85:
                health_status = "Excellent"
            elif farm_score >= 70:
                health_status = "Good"
            elif farm_score >= 40:
                health_status = "Fair"
            else:
                health_status = "Poor"

        return jsonify({
            "farm_id": farm[0],
            "farm_name": farm[1],
            "total_crops": len(crops),
            "assessed_crops": assessed_crops,
            "crops_without_observations": crops_without_observations,
            "crops_with_unknown_condition": crops_with_unknown_condition,
            "health_counts": counts,
            "farm_health_score": farm_score,
            "health_status": health_status,
            "crop_details": crop_details
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        connection.close()

# API 31: Smart Farmer Action Advisor
@api.route("/api/crops/<int:crop_id>/advice", methods=["GET"])
def get_crop_advice(crop_id):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Check whether the crop exists
        cursor.execute("""
            SELECT crop_id, crop_name, variety
            FROM crops
            WHERE crop_id = ?
        """, (crop_id,))

        crop = cursor.fetchone()

        if crop is None:
            return jsonify({"error": "Crop not found"}), 404

        # Get the latest observation
        cursor.execute("""
            SELECT observation_id, observation_date,
                   crop_condition, notes
            FROM observations
            WHERE crop_id = ?
            ORDER BY observation_date DESC,
                     observation_id DESC
            LIMIT 1
        """, (crop_id,))

        observation = cursor.fetchone()

        if observation is None:
            return jsonify({
                "crop_id": crop[0],
                "crop_name": crop[1],
                "condition": "No observations",
                "advice": [
                    "Record a crop observation to receive suitable guidance.",
                    "Inspect the leaves, stems, and soil regularly."
                ]
            }), 200

        condition = (observation[2] or "").strip().lower()

        recommendations = {
            "healthy": [
                "Continue regular watering based on soil moisture.",
                "Monitor the crop regularly for early signs of disease.",
                "Maintain proper spacing and field cleanliness."
            ],
            "mild": [
                "Inspect affected leaves and identify visible symptoms.",
                "Check soil moisture and avoid overwatering.",
                "Monitor the crop closely for changes in the coming days."
            ],
            "moderate": [
                "Inspect affected plants carefully and identify the spread of symptoms.",
                "Remove severely affected plant parts where appropriate.",
                "Seek advice from an agricultural expert about suitable treatment."
            ],
            "severe": [
                "Inspect the affected crop immediately.",
                "Avoid moving potentially infected plant material to healthy areas.",
                "Contact an agricultural expert for diagnosis and treatment guidance."
            ]
        }

        advice = recommendations.get(
            condition,
            [
                "Record a clear observation of the crop condition.",
                "Inspect the crop and consult an agricultural expert if symptoms are visible."
            ]
        )

        return jsonify({
            "crop_id": crop[0],
            "crop_name": crop[1],
            "variety": crop[2],
            "observation_id": observation[0],
            "observation_date": observation[1],
            "condition": observation[2],
            "notes": observation[3],
            "recommendations": advice,
            "advice_type": "rule_based"
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        connection.close()

# ==========================================
# CropSentry AI Agricultural Advisor
# ==========================================

@api.route("/api/ai-advisor/chat", methods=["POST"])
def ai_advisor_chat():

    data = request.get_json(silent=True) or {}

    question = data.get("question", "").strip()
    language = data.get("language", "English")

    allowed_languages = ["English", "Hindi", "Kannada"]

    if not question:
        return jsonify({
            "success": False,
            "error": "Please enter your question"
        }), 400

    if language not in allowed_languages:
        return jsonify({
            "success": False,
            "error": "Unsupported language"
        }), 400

    farm_context = data.get("farm_context", {})
    history = data.get("history", [])

    if not isinstance(farm_context, dict):
        return jsonify({
            "success": False,
            "error": "Invalid farm context"
        }), 400

    if not isinstance(history, list):
        return jsonify({
            "success": False,
            "error": "Invalid conversation history"
        }), 400

    try:
        answer = generate_advice(
            question=question,
            language=language,
            farm_context=farm_context,
            history=history[-10:]
        )

        return jsonify({
            "success": True,
            "language": language,
            "answer": answer
        }), 200

    except Exception:
        return jsonify({
            "success": False,
            "error": "AI service is temporarily unavailable"
        }), 500
        
        


