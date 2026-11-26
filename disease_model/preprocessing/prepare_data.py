
import csv
import json
from pathlib import Path

import tensorflow as tf


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

SPLIT_DIR = PROJECT_DIR / "datasets" / "splits"

IMAGE_SIZE = 224
BATCH_SIZE = 32

AUTOTUNE = tf.data.AUTOTUNE


# ==========================================
# 2. LOAD CLASS NAMES
# ==========================================

def load_class_names():

    class_file = SPLIT_DIR / "class_names.json"

    with open(class_file, "r", encoding="utf-8") as file:
        class_names = json.load(file)

    print("\nNumber of disease classes:", len(class_names))

    return class_names


# ==========================================
# 3. LOAD CSV DATA
# ==========================================

def load_csv_data(filename):

    csv_path = SPLIT_DIR / filename

    image_paths = []
    labels = []

    with open(csv_path, "r", encoding="utf-8-sig",
              newline="") as file:

        reader = csv.DictReader(file)

        for row in reader:

            image_path = PROJECT_DIR / row["filepath"]

            image_paths.append(str(image_path))
            labels.append(int(row["label"]))

    print(filename, "images:", len(image_paths))

    return image_paths, labels


# ==========================================
# 4. IMAGE PREPROCESSING
# ==========================================

def preprocess_image(image_path, label):

    image = tf.io.read_file(image_path)

    image = tf.io.decode_image(
        image,
        channels=3,
        expand_animations=False
    )

    image.set_shape([None, None, 3])

    image = tf.image.resize(
        image,
        [IMAGE_SIZE, IMAGE_SIZE]
    )

    # MobileNetV2 preprocessing
    image = tf.keras.applications.mobilenet_v2.preprocess_input(
        image
    )

    return image, label


# ==========================================
# 5. CREATE TENSORFLOW DATASET
# ==========================================

def create_dataset(filename, training=False):

    image_paths, labels = load_csv_data(filename)

    dataset = tf.data.Dataset.from_tensor_slices(
        (image_paths, labels)
    )

    if training:

        dataset = dataset.shuffle(
            buffer_size=10000,
            reshuffle_each_iteration=True
        )

    dataset = dataset.map(
        preprocess_image,
        num_parallel_calls=AUTOTUNE
    )

    dataset = dataset.batch(BATCH_SIZE)

    dataset = dataset.prefetch(AUTOTUNE)

    return dataset


# ==========================================
# 6. PREPARE ALL DATASETS
# ==========================================

def prepare_data():

    print("\n" + "=" * 60)
    print("CROPSENTRY AI - IMAGE PREPROCESSING")
    print("=" * 60)

    class_names = load_class_names()

    train_dataset = create_dataset(
        "train.csv",
        training=True
    )

    validation_dataset = create_dataset(
        "validation.csv"
    )

    test_dataset = create_dataset(
        "test.csv"
    )

    # ======================================
    # 7. VERIFY IMAGE SHAPES
    # ======================================

    print("\nChecking processed image batches...")

    for images, labels in train_dataset.take(1):

        print("Image batch shape:", images.shape)
        print("Label batch shape:", labels.shape)

        print(
            "Minimum pixel value:",
            float(tf.reduce_min(images))
        )

        print(
            "Maximum pixel value:",
            float(tf.reduce_max(images))
        )

    # ======================================
    # 8. DISPLAY DATASET INFORMATION
    # ======================================

    print("\n" + "=" * 60)
    print("PREPROCESSING SUMMARY")
    print("=" * 60)

    print("Number of classes:", len(class_names))
    print("Image size:", IMAGE_SIZE, "x", IMAGE_SIZE)
    print("Batch size:", BATCH_SIZE)

    print("Training batches:", len(train_dataset))
    print("Validation batches:", len(validation_dataset))
    print("Testing batches:", len(test_dataset))

    print("\nImage preprocessing completed successfully!")

    return (
        train_dataset,
        validation_dataset,
        test_dataset,
        class_names
    )


# ==========================================
# 9. MAIN FUNCTION
# ==========================================

if __name__ == "__main__":

    try:

        prepare_data()

    except Exception as error:

        print("\nPREPROCESSING FAILED!")
        print("Error:", error)

        raise
