
import csv
import json
from pathlib import Path
from collections import Counter

# Project directory
PROJECT_DIR = Path(__file__).resolve().parents[2]

# Dataset directories
SPLIT_DIR = PROJECT_DIR / "datasets" / "splits"
REPORT_DIR = PROJECT_DIR / "disease_model" / "evaluation"

CSV_FILES = ["train.csv", "validation.csv", "test.csv"]


def verify_dataset():

    print("\n" + "=" * 60)
    print("CROPSENTRY AI - IMAGE PATH VERIFICATION")
    print("=" * 60)

    # Load class names
    class_file = SPLIT_DIR / "class_names.json"

    with open(class_file, "r", encoding="utf-8") as file:
        class_names = json.load(file)

    label_mapping = {
        int(label): name
        for label, name in class_names.items()
    }

    all_paths = set()
    class_counts = Counter()

    total_images = 0
    missing_images = 0
    incorrect_labels = 0

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    report_path = REPORT_DIR / "class_distribution_by_split.csv"

    with open(report_path, "w", newline="", encoding="utf-8") as report:

        writer = csv.writer(report)

        writer.writerow([
            "split",
            "label",
            "class_name",
            "image_count"
        ])

        for filename in CSV_FILES:

            csv_path = SPLIT_DIR / filename
            split_name = filename.replace(".csv", "")

            print(f"\nChecking {filename}...")

            if not csv_path.exists():
                print("ERROR: CSV file not found!")
                continue

            split_count = 0
            split_paths = set()
            split_classes = Counter()

            with open(csv_path, "r", encoding="utf-8-sig",
                      newline="") as file:

                reader = csv.DictReader(file)

                for row in reader:

                    total_images += 1
                    split_count += 1

                    relative_path = Path(row["filepath"])
                    image_path = PROJECT_DIR / relative_path

                    try:
                        label = int(row["label"])
                    except (ValueError, TypeError):
                        incorrect_labels += 1
                        continue

                    class_name = row["class_name"]

                    if label_mapping.get(label) != class_name:
                        incorrect_labels += 1

                    if not image_path.is_file():
                        missing_images += 1

                    if str(relative_path) in split_paths:
                        print("Duplicate within split:", relative_path)

                    split_paths.add(str(relative_path))

                    if str(relative_path) in all_paths:
                        print("Duplicate across splits:", relative_path)

                    all_paths.add(str(relative_path))

                    split_classes[class_name] += 1
                    class_counts[class_name] += 1

            print("Images checked:", split_count)

            for name, count in sorted(split_classes.items()):
                label = next(
                    key for key, value in label_mapping.items()
                    if value == name
                )

                writer.writerow([
                    split_name,
                    label,
                    name,
                    count
                ])

    print("\n" + "=" * 60)
    print("FINAL VERIFICATION REPORT")
    print("=" * 60)

    print("Total images checked:", total_images)
    print("Missing images:", missing_images)
    print("Incorrect labels:", incorrect_labels)
    print("Disease classes:", len(class_names))

    print("\nImages per disease category:")

    for name, count in sorted(class_counts.items()):
        print(f"{name}: {count}")

    print("\nReport saved at:")
    print(report_path)

    if missing_images == 0 and incorrect_labels == 0:
        print("\nDATASET PATH AND LABEL VERIFICATION PASSED!")
    else:
        print("\nWARNING: Please investigate the errors.")

    print("=" * 60)


if __name__ == "__main__":
    verify_dataset()
