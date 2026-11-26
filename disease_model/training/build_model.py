
import sys
import csv
import json
from pathlib import Path

import tensorflow as tf

# ==========================================
# CROPSENTRY AI - MOBILENETV2 MODEL TRAINING
# ==========================================

print("=" * 65)
print("CROPSENTRY AI - DEEP LEARNING MODEL DEVELOPMENT")
print("=" * 65)

# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(PROJECT_DIR))

from disease_model.preprocessing.prepare_data import create_dataset

SPLIT_DIR = PROJECT_DIR / "datasets" / "splits"

MODEL_DIR = PROJECT_DIR / "disease_model" / "saved_model"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = MODEL_DIR / "cropsentry_mobilenetv2.keras"

CLASS_NAMES_PATH = SPLIT_DIR / "class_names.json"

IMAGE_SIZE = 224
BATCH_SIZE = 32
EPOCHS = 15

# ==========================================
# 2. LOAD CLASS NAMES
# ==========================================

with open(
    CLASS_NAMES_PATH,
    "r",
    encoding="utf-8"
) as file:

    class_names = json.load(file)

NUM_CLASSES = len(class_names)

print("\nNumber of disease classes:", NUM_CLASSES)
print("Image size:", IMAGE_SIZE)
print("Batch size:", BATCH_SIZE)
print("Training epochs:", EPOCHS)

if NUM_CLASSES != 38:
    raise ValueError(
        f"Expected 38 classes, found {NUM_CLASSES}"
    )

# ==========================================
# 3. COUNT DATASET IMAGES
# ==========================================

def count_images(filename):

    csv_path = SPLIT_DIR / filename

    with open(
        csv_path,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        return sum(1 for row in csv.DictReader(file))

# ==========================================
# 4. LOAD TRAINING DATASET
# ==========================================

print("\nLoading training dataset...")

train_ds = create_dataset(
    "train.csv",
    training=True
)

train_count = count_images("train.csv")

# ==========================================
# 5. LOAD VALIDATION DATASET
# ==========================================

print("\nLoading validation dataset...")

val_ds = create_dataset(
    "validation.csv"
)

val_count = count_images("validation.csv")

print("\nTraining images:", train_count)
print("Validation images:", val_count)

print("\nDatasets loaded successfully!")

# ==========================================
# 6. LOAD MOBILENETV2
# ==========================================

print("\nLoading MobileNetV2 base model...")

base_model = tf.keras.applications.MobileNetV2(
    input_shape=(IMAGE_SIZE, IMAGE_SIZE, 3),
    include_top=False,
    weights="imagenet"
)

# Freeze pretrained layers
base_model.trainable = False

print("MobileNetV2 loaded successfully!")

# ==========================================
# 7. BUILD CLASSIFICATION MODEL
# ==========================================

inputs = tf.keras.Input(
    shape=(IMAGE_SIZE, IMAGE_SIZE, 3),
    name="input_image"
)

# Images are already normalized to [-1, 1]
# by prepare_data.py using preprocess_input().
# Therefore, no additional rescaling is required.

x = base_model(
    inputs,
    training=False
)

x = tf.keras.layers.GlobalAveragePooling2D()(x)

x = tf.keras.layers.Dropout(0.3)(x)

outputs = tf.keras.layers.Dense(
    NUM_CLASSES,
    activation="softmax",
    name="disease_predictions"
)(x)

model = tf.keras.Model(
    inputs=inputs,
    outputs=outputs,
    name="CropSentry_MobileNetV2"
)

# ==========================================
# 8. COMPILE MODEL
# ==========================================

model.compile(
    optimizer=tf.keras.optimizers.Adam(
        learning_rate=0.001
    ),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

print("\nModel compiled successfully!")

# ==========================================
# 9. DISPLAY MODEL SUMMARY
# ==========================================

print("\nMODEL ARCHITECTURE")
print("=" * 65)

model.summary()

# ==========================================
# 10. TRAINING CALLBACKS
# ==========================================

callbacks = [

    tf.keras.callbacks.ModelCheckpoint(
        filepath=str(MODEL_PATH),
        monitor="val_accuracy",
        save_best_only=True,
        mode="max",
        verbose=1
    ),

    tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=4,
        restore_best_weights=True,
        verbose=1
    ),

    tf.keras.callbacks.ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.2,
        patience=2,
        min_lr=0.000001,
        verbose=1
    )
]

# ==========================================
# 11. START MODEL TRAINING
# ==========================================

print("\n" + "=" * 65)
print("STARTING CROPSENTRY AI MODEL TRAINING")
print("=" * 65)

history = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=EPOCHS,
    callbacks=callbacks,
    verbose=1
)

# ==========================================
# 12. SAVE CLASS NAMES
# ==========================================

with open(
    MODEL_DIR / "class_names.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        class_names,
        file,
        indent=4
    )

# ==========================================
# 13. SAVE TRAINING HISTORY
# ==========================================

history_data = {
    key: [float(value) for value in values]
    for key, values in history.history.items()
}

with open(
    MODEL_DIR / "training_history.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        history_data,
        file,
        indent=4
    )

# ==========================================
# 14. FINAL TRAINING SUMMARY
# ==========================================

best_accuracy = max(
    history.history["val_accuracy"]
)

print("\n" + "=" * 65)
print("CROPSENTRY AI MODEL TRAINING COMPLETED")
print("=" * 65)

print("Architecture: MobileNetV2")
print("Number of classes:", NUM_CLASSES)

print("Training images:", train_count)
print("Validation images:", val_count)

print(
    "Best validation accuracy:",
    round(best_accuracy * 100, 2),
    "%"
)

print("\nBest model saved at:")
print(MODEL_PATH)

print("\nClass names saved successfully!")
print("Training history saved successfully!")

print("\nNEXT STEP: MODEL EVALUATION")

print("=" * 65)