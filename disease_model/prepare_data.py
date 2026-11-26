
import csv
import json
from pathlib import Path

import tensorflow as tf

# ==========================================
# CROPSENTRY AI - IMAGE PREPROCESSING
# ==========================================

print("=" * 60)
print("CROPSENTRY AI - IMAGE PREPROCESSING")
print("=" * 60)

# ==========================================
# PROJECT PATHS
# ==========================================

# Go back to the main project folder
PROJECT_DIR = Path(__file__).resolve().parents[2]

# Dataset folder is outside disease_model
SPLIT_DIR = PROJECT_DIR / "datasets" / "splits"

IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32
AUTOTUNE = tf.data.AUTOTUNE

# ==========================================
# LOAD CLASS NAMES
# ==========================================

with open(
    SPLIT_DIR / "class_names.json",
    "r",
    encoding="utf-8"
) as file:
    class_names = json.load(file)

NUM_CLASSES = len(class_names)

print("\nNumber of classes:", NUM_CLASSES)
print("Image size:", IMAGE_SIZE)
print("Batch size:", BATCH_SIZE)


# ==========================================
# LOAD CSV FILES
# ==========================================

def load_split(filename):

    csv_path = SPLIT_DIR / filename

    image_paths = []
    labels = []

    with open(
        csv_path,
        "r",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            image_path = PROJECT_DIR / row["filepath"]
            label = int(row["label"])

            if not image_path.is_file():
                raise FileNotFoundError(
                    f"Image not found: {image_path}"
                )

            if label < 0 or label >= NUM_CLASSES:
                raise ValueError(
                    f"Invalid label: {label}"
                )

            image_paths.append(str(image_path))
            labels.append(label)

    return image_paths, labels


# ==========================================
# IMAGE PREPROCESSING
# ==========================================

def preprocess_image(image_path, label):

    image = tf.io.read_file(image_path)

    image = tf.io.decode_image(
        image,
        channels=3,
        expand_animations=False
    )

    image.set_shape([None, None, 3])

    # Resize image
    image = tf.image.resize(
        image,
        IMAGE_SIZE
    )

    # Normalize to [0, 1] for augmentation
    image = tf.cast(image, tf.float32) / 255.0

    return image, label


# ==========================================
# MOBILENETV2 PREPROCESSING
# ==========================================

def mobilenet_preprocess(image, label):

    # MobileNetV2 expects pixel values in [-1, 1]
    image = tf.keras.applications.mobilenet_v2.preprocess_input(
        image * 255.0
    )

    return image, label


# ==========================================
# CREATE TENSORFLOW DATASETS
# ==========================================

def create_dataset(filename, training=False):

    paths, labels = load_split(filename)

    dataset = tf.data.Dataset.from_tensor_slices(
        (paths, labels)
    )

    if training:

        dataset = dataset.shuffle(
            buffer_size=min(len(paths), 5000),
            seed=42
        )

    dataset = dataset.map(
        preprocess_image,
        num_parallel_calls=AUTOTUNE
    )

    # Augmentation only for training data
    if training:

        augmentation = tf.keras.Sequential([

            tf.keras.layers.RandomFlip("horizontal"),

            tf.keras.layers.RandomRotation(0.1),

            tf.keras.layers.RandomZoom(0.1)

        ])

        dataset = dataset.map(
            lambda image, label: (
                augmentation(image, training=True),
                label
            ),
            num_parallel_calls=AUTOTUNE
        )

    # Apply MobileNetV2 preprocessing
    dataset = dataset.map(
        mobilenet_preprocess,
        num_parallel_calls=AUTOTUNE
    )

    dataset = dataset.batch(BATCH_SIZE)

    dataset = dataset.prefetch(AUTOTUNE)

    print(
        f"{filename}: {len(paths)} images loaded"
    )

    return dataset, len(paths)


# ==========================================
# MAIN EXECUTION
# ==========================================

def main():

    print("\nLoading training dataset...")

    train_ds, train_count = create_dataset(
        "train.csv",
        training=True
    )

    print("\nLoading validation dataset...")

    val_ds, val_count = create_dataset(
        "validation.csv"
    )

    print("\nLoading testing dataset...")

    test_ds, test_count = create_dataset(
        "test.csv"
    )

    # Inspect one training batch
    images, labels = next(iter(train_ds))

    print("\n" + "=" * 60)
    print("PREPROCESSING RESULTS")
    print("=" * 60)

    print("Training images:", train_count)
    print("Validation images:", val_count)
    print("Testing images:", test_count)

    print(
        "Total images:",
        train_count + val_count + test_count
    )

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

    print("\nNumber of disease classes:", NUM_CLASSES)

    print("\nIMAGE PREPROCESSING COMPLETED!")

    print("Datasets are ready for MobileNetV2 training.")

    print("=" * 60)


if __name__ == "__main__":
    main()
