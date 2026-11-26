import sys
from pathlib import Path
PROJECT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_DIR))

import json
import csv
from pathlib import Path

import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

# =====================================================
# CROPSENTRY AI - MODEL EVALUATION
# =====================================================

print("=" * 65)
print("CROPSENTRY AI - MODEL EVALUATION")
print("=" * 65)

# =====================================================
# 1. PROJECT PATHS
# =====================================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

MODEL_DIR = PROJECT_DIR / "disease_model" / "saved_model"

MODEL_PATH = MODEL_DIR / "cropsentry_mobilenetv2.keras"

CLASS_NAMES_PATH = MODEL_DIR / "class_names.json"

OUTPUT_DIR = PROJECT_DIR / "disease_model" / "evaluation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# =====================================================
# 2. LOAD CLASS NAMES
# =====================================================

with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as file:
    class_names_dict = json.load(file)

class_names = [
    class_names_dict[str(i)]
    for i in range(len(class_names_dict))
]

NUM_CLASSES = len(class_names)

print("\nNumber of disease classes:", NUM_CLASSES)

# =====================================================
# 3. LOAD TRAINED MODEL
# =====================================================

print("\nLoading trained MobileNetV2 model...")

if not MODEL_PATH.is_file():
    raise FileNotFoundError(
        f"Trained model not found: {MODEL_PATH}"
    )

model = tf.keras.models.load_model(str(MODEL_PATH))

print("Model loaded successfully!")

# =====================================================
# 4. LOAD TEST DATASET
# =====================================================

print("\nLoading unseen testing dataset...")

from disease_model.preprocessing.prepare_data import (
    create_dataset
)

test_ds = create_dataset(
    "test.csv",
    training=False
)

print("\nTesting dataset loaded successfully!")

# =====================================================
# 5. EVALUATE MODEL
# =====================================================

print("\n" + "=" * 65)
print("RUNNING MODEL EVALUATION")
print("=" * 65)

test_loss, test_accuracy = model.evaluate(
    test_ds,
    verbose=1
)

# =====================================================
# 6. GENERATE PREDICTIONS
# =====================================================

print("\nGenerating predictions...")

y_true = np.concatenate([
    labels.numpy()
    for images, labels in test_ds
])

predictions = model.predict(
    test_ds,
    verbose=1
)

y_pred = np.argmax(predictions, axis=1)

# =====================================================
# 7. CALCULATE PERFORMANCE METRICS
# =====================================================

accuracy = accuracy_score(y_true, y_pred)

precision = precision_score(
    y_true,
    y_pred,
    average="weighted",
    zero_division=0
)

recall = recall_score(
    y_true,
    y_pred,
    average="weighted",
    zero_division=0
)

f1 = f1_score(
    y_true,
    y_pred,
    average="weighted",
    zero_division=0
)

# =====================================================
# 8. DISPLAY RESULTS
# =====================================================

print("\n" + "=" * 65)
print("CROPSENTRY AI - FINAL TEST RESULTS")
print("=" * 65)

print(f"Test Loss      : {test_loss:.4f}")
print(f"Test Accuracy  : {accuracy * 100:.2f}%")
print(f"Precision      : {precision * 100:.2f}%")
print(f"Recall         : {recall * 100:.2f}%")
print(f"F1 Score       : {f1 * 100:.2f}%")

print("=" * 65)

# =====================================================
# 9. CLASSIFICATION REPORT
# =====================================================

print("\nCLASSIFICATION REPORT")
print("=" * 65)

report = classification_report(
    y_true,
    y_pred,
    labels=np.arange(NUM_CLASSES),
    target_names=class_names,
    zero_division=0
)

print(report)

report_path = OUTPUT_DIR / "classification_report.txt"

with open(report_path, "w", encoding="utf-8") as file:
    file.write(report)

# =====================================================
# 10. SAVE PERFORMANCE METRICS
# =====================================================

metrics = {
    "architecture": "MobileNetV2",
    "number_of_classes": NUM_CLASSES,
    "test_images": int(len(y_true)),
    "test_loss": float(test_loss),
    "test_accuracy": float(accuracy),
    "precision_weighted": float(precision),
    "recall_weighted": float(recall),
    "f1_score_weighted": float(f1)
}

metrics_path = OUTPUT_DIR / "evaluation_metrics.json"

with open(metrics_path, "w", encoding="utf-8") as file:
    json.dump(metrics, file, indent=4)

# =====================================================
# 11. SAVE PER-CLASS METRICS
# =====================================================

class_report = classification_report(
    y_true,
    y_pred,
    labels=np.arange(NUM_CLASSES),
    target_names=class_names,
    output_dict=True,
    zero_division=0
)

csv_path = OUTPUT_DIR / "class_wise_metrics.csv"

with open(
    csv_path,
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "Disease Class",
        "Precision",
        "Recall",
        "F1 Score",
        "Support"
    ])

    for name in class_names:

        values = class_report[name]

        writer.writerow([
            name,
            values["precision"],
            values["recall"],
            values["f1-score"],
            values["support"]
        ])

# =====================================================
# 12. GENERATE CONFUSION MATRIX
# =====================================================

print("\nGenerating confusion matrix...")

cm = confusion_matrix(
    y_true,
    y_pred,
    labels=np.arange(NUM_CLASSES)
)

plt.figure(figsize=(22, 20))

plt.imshow(
    cm,
    interpolation="nearest",
    cmap="Blues"
)

plt.title(
    "CropSentry AI - Confusion Matrix",
    fontsize=18
)

plt.colorbar()

positions = np.arange(NUM_CLASSES)

plt.xticks(
    positions,
    class_names,
    rotation=90,
    fontsize=7
)

plt.yticks(
    positions,
    class_names,
    fontsize=7
)

plt.xlabel("Predicted Disease Class")
plt.ylabel("Actual Disease Class")

plt.tight_layout()

confusion_path = OUTPUT_DIR / "confusion_matrix.png"

plt.savefig(
    confusion_path,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# =====================================================
# 13. FINAL SUMMARY
# =====================================================

print("\n" + "=" * 65)
print("CROPSENTRY AI MODEL EVALUATION COMPLETED")
print("=" * 65)

print("\nTest images evaluated:", len(y_true))

print(f"Test accuracy: {accuracy * 100:.2f}%")

print("\nGenerated files:")

print("- evaluation_metrics.json")
print("- classification_report.txt")
print("- class_wise_metrics.csv")
print("- confusion_matrix.png")

print("\nOutput folder:")
print(OUTPUT_DIR)

print("\nNEXT STEP: INDIVIDUAL IMAGE PREDICTION TESTING")

print("=" * 65)
