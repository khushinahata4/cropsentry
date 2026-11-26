
import json
from pathlib import Path

import numpy as np
import tensorflow as tf


# ==========================================
# CROPSENTRY AI - IMAGE PREDICTION
# ==========================================

print("=" * 60)
print("CROPSENTRY AI - INDIVIDUAL IMAGE PREDICTION")
print("=" * 60)


# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

MODEL_DIR = PROJECT_DIR / "disease_model" / "saved_model"

MODEL_PATH = MODEL_DIR / "cropsentry_mobilenetv2.keras"

CLASS_NAMES_PATH = MODEL_DIR / "class_names.json"

IMAGE_SIZE = (224, 224)


# ==========================================
# 2. LOAD TRAINED MODEL
# ==========================================

print("\nLoading trained MobileNetV2 model...")

model = tf.keras.models.load_model(MODEL_PATH)

print("Model loaded successfully!")


# ==========================================
# 3. LOAD CLASS NAMES
# ==========================================

with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as file:

    class_names = json.load(file)

print("Number of classes:", len(class_names))


# ==========================================
# 4. PREPROCESS IMAGE
# ==========================================

def preprocess_image(image_path):

    image = tf.keras.utils.load_img(
        image_path,
        target_size=IMAGE_SIZE
    )

    image = tf.keras.utils.img_to_array(image)

    image = tf.keras.applications.mobilenet_v2.preprocess_input(
        image
    )

    image = np.expand_dims(image, axis=0)

    return image


# ==========================================
# 5. PREDICT DISEASE
# ==========================================

def predict_disease(image_path):

    image = preprocess_image(image_path)

    predictions = model.predict(image, verbose=0)[0]

    predicted_index = int(np.argmax(predictions))

    predicted_class = class_names[str(predicted_index)]

    confidence = float(predictions[predicted_index]) * 100

    top_indices = np.argsort(predictions)[-3:][::-1]

    print("\n" + "=" * 60)
    print("CROPSENTRY AI - PREDICTION RESULTS")
    print("=" * 60)

    print("\nImage:", image_path.name)

    print(
        "\nPredicted disease:",
        predicted_class.replace("___", " - ").replace("_", " ")
    )

    print(f"\nConfidence: {confidence:.2f}%")

    print("\nTOP 3 PREDICTIONS")
    print("-" * 40)

    for index in top_indices:

        name = class_names[str(int(index))]

        score = float(predictions[index]) * 100

        print(f"{name}: {score:.2f}%")

    print("\nIMAGE PREDICTION COMPLETED!")


# ==========================================
# 6. MAIN EXECUTION
# ==========================================

if __name__ == "__main__":

    image_input = input(
        "\nEnter plant leaf image path: "
    ).strip().strip('"')

    image_path = Path(image_input)

    if not image_path.is_absolute():

        image_path = PROJECT_DIR / image_path

    if not image_path.is_file():

        raise FileNotFoundError(
            f"Image not found: {image_path}"
        )

    predict_disease(image_path)
