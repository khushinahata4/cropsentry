
import joblib
import numpy as np
import pandas as pd

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
    average_precision_score
)

# ============================================================
# CROPSENTRY - SPIKE DETECTION CLASSIFICATION EXPERIMENT
# ============================================================

ROOT = Path(__file__).resolve().parents[3]

TRAIN_PATH = (
    ROOT / "environmental_model" / "preprocessing"
    / "era5land_soil_moisture_training_data.csv"
)

EVALUATION_PATH = (
    ROOT / "environmental_model" / "training"
    / "era5land_2026_model_evaluation.csv"
)

OUTPUT_DIR = ROOT / "environmental_model" / "training"

OUTPUT_PATH = OUTPUT_DIR / "era5land_2026_spike_detection_results.csv"

SPIKE_THRESHOLD = 0.05
VALIDATION_START = pd.Timestamp("2023-01-01")

SURFACE_COLUMN = "soil_moisture_0_to_7cm (m³/m³)"

SOIL_COLUMNS = [
    "soil_moisture_0_to_7cm (m³/m³)",
    "soil_moisture_7_to_28cm (m³/m³)",
    "soil_moisture_28_to_100cm (m³/m³)",
    "soil_moisture_100_to_255cm (m³/m³)",
]

WEATHER_COLUMNS = [
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "WS2M",
    "PRECTOTCORR",
]

FEATURE_COLUMNS = SOIL_COLUMNS + WEATHER_COLUMNS + [
    "day_of_year_sin",
    "day_of_year_cos",
    "rainfall_2day_total",
    "surface_moisture_change_1day",
]


def prepare_features(data):

    data = data.copy()

    data["date"] = pd.to_datetime(data["date"])

    day_of_year = data["date"].dt.day_of_year

    data["day_of_year_sin"] = np.sin(
        2 * np.pi * day_of_year / 365.25
    )

    data["day_of_year_cos"] = np.cos(
        2 * np.pi * day_of_year / 365.25
    )

    data["rainfall_2day_total"] = (
        data["PRECTOTCORR"]
        + data["PRECTOTCORR"].shift(1)
    )

    data["surface_moisture_change_1day"] = (
        data[SURFACE_COLUMN]
        - data[SURFACE_COLUMN].shift(1)
    )

    return data


def create_classifier():

    return RandomForestClassifier(
        n_estimators=500,
        max_features="sqrt",
        min_samples_leaf=3,
        class_weight="balanced_subsample",
        random_state=42,
        n_jobs=-1
    )


def main():

    print("=" * 75)
    print("CROPSENTRY - SPIKE DETECTION MODEL EXPERIMENT")
    print("=" * 75)

    # --------------------------------------------------------
    # 1. LOAD HISTORICAL TRAINING DATA
    # --------------------------------------------------------

    print("\nLoading historical training data...")

    historical = pd.read_csv(
        TRAIN_PATH,
        parse_dates=["date", "target_date"]
    )

    historical = historical.sort_values("date").reset_index(drop=True)

    print("Historical training records:", len(historical))

    # --------------------------------------------------------
    # 2. CREATE THE SPIKE CLASSIFICATION TARGET
    # --------------------------------------------------------

    print("\nCreating historical spike labels...")

    historical = prepare_features(historical)

    historical["actual_moisture_change"] = (
        historical["target_next_day"]
        - historical[SURFACE_COLUMN]
    )

    historical["is_spike"] = (
        historical["actual_moisture_change"] >= SPIKE_THRESHOLD
    ).astype(int)

    historical = historical.dropna(
        subset=FEATURE_COLUMNS + ["target_next_day", "target_date"]
    ).copy()

    # Only use historical targets through December 2025.
    historical = historical[
        historical["target_date"] <= pd.Timestamp("2025-12-31")
    ].copy()

    print("Historical usable records:", len(historical))
    print("Historical spike events:", int(historical["is_spike"].sum()))
    print("Historical non-spike records:", int((historical["is_spike"] == 0).sum()))

    # --------------------------------------------------------
    # 3. CHRONOLOGICAL TRAINING / VALIDATION SPLIT
    # --------------------------------------------------------

    train = historical[
        historical["target_date"] < VALIDATION_START
    ].copy()

    validation = historical[
        historical["target_date"] >= VALIDATION_START
    ].copy()

    if train["is_spike"].nunique() < 2:
        raise ValueError("Training data does not contain both classes.")

    if validation["is_spike"].sum() == 0:
        raise ValueError("Validation data contains no spike events.")

    print("\nCHRONOLOGICAL SPLIT")
    print("-" * 65)

    print("Training records:", len(train))
    print("Training spikes:", int(train["is_spike"].sum()))

    print("Validation records:", len(validation))
    print("Validation spikes:", int(validation["is_spike"].sum()))

    # --------------------------------------------------------
    # 4. TRAIN TEMPORARY MODEL FOR THRESHOLD SELECTION
    # --------------------------------------------------------

    print("\nTraining historical validation classifier...")

    validation_model = create_classifier()

    validation_model.fit(
        train[FEATURE_COLUMNS],
        train["is_spike"]
    )

    validation_probabilities = validation_model.predict_proba(
        validation[FEATURE_COLUMNS]
    )[:, 1]

    # --------------------------------------------------------
    # 5. SELECT THRESHOLD USING HISTORICAL VALIDATION ONLY
    # --------------------------------------------------------

    print("\nSelecting classification threshold...")

    best_threshold = 0.50
    best_f1 = -1

    for threshold in np.arange(0.05, 0.96, 0.05):

        predictions = (
            validation_probabilities >= threshold
        ).astype(int)

        score = f1_score(
            validation["is_spike"],
            predictions,
            zero_division=0
        )

        if score > best_f1:
            best_f1 = score
            best_threshold = float(threshold)

    print("Selected threshold:", round(best_threshold, 3))
    print("Validation F1:", round(best_f1, 4))

    # --------------------------------------------------------
    # 6. TRAIN FINAL EXPERIMENTAL CLASSIFIER ON 2015-2025
    # --------------------------------------------------------

    print("\nTraining final historical spike classifier...")

    final_model = create_classifier()

    final_model.fit(
        historical[FEATURE_COLUMNS],
        historical["is_spike"]
    )

    # --------------------------------------------------------
    # 7. LOAD UNSEEN 2026 EVALUATION DATA
    # --------------------------------------------------------

    print("\nLoading unseen 2026 evaluation data...")

    test = pd.read_csv(
        EVALUATION_PATH,
        parse_dates=["date", "target_date"]
    )

    test = test.sort_values("date").reset_index(drop=True)

    test["actual_moisture_change"] = (
        test["actual_next_day"]
        - test[SURFACE_COLUMN]
    )

    test["actual_spike"] = (
        test["actual_moisture_change"] >= SPIKE_THRESHOLD
    ).astype(int)

    # --------------------------------------------------------
    # 8. GENERATE 2026 SPIKE PREDICTIONS
    # --------------------------------------------------------

    print("\nGenerating 2026 spike predictions...")

    probabilities = final_model.predict_proba(
        test[FEATURE_COLUMNS]
    )[:, 1]

    test["spike_probability"] = probabilities

    test["predicted_spike"] = (
        test["spike_probability"] >= best_threshold
    ).astype(int)

    # --------------------------------------------------------
    # 9. EVALUATE UNSEEN 2026 RESULTS
    # --------------------------------------------------------

    actual = test["actual_spike"]
    predicted = test["predicted_spike"]

    print("\n2026 SPIKE CLASSIFICATION PERFORMANCE")
    print("-" * 65)

    print("Evaluation records:", len(test))
    print("Actual spike events:", int(actual.sum()))
    print("Predicted spike events:", int(predicted.sum()))
    print("Classification threshold:", round(best_threshold, 3))

    print("\nClassification report:")

    print(
        classification_report(
            actual,
            predicted,
            labels=[0, 1],
            target_names=["Non-spike", "Spike"],
            zero_division=0
        )
    )

    print("Confusion matrix:")
    print(confusion_matrix(actual, predicted, labels=[0, 1]))

    print("Spike precision:", round(
        precision_score(actual, predicted, zero_division=0), 4
    ))

    print("Spike recall:", round(
        recall_score(actual, predicted, zero_division=0), 4
    ))

    print("Spike F1:", round(
        f1_score(actual, predicted, zero_division=0), 4
    ))

    print("Average precision (PR-AUC):", round(
        average_precision_score(actual, probabilities), 4
    ))

    # --------------------------------------------------------
    # 10. DISPLAY INDIVIDUAL SPIKE EVENTS
    # --------------------------------------------------------

    print("\nACTUAL SPIKE EVENTS")
    print("-" * 75)

    actual_events = test[test["actual_spike"] == 1]

    display_columns = [
        "target_date",
        "actual_moisture_change",
        "spike_probability",
        "predicted_spike",
        "actual_spike",
        "PRECTOTCORR",
        "rainfall_2day_total",
    ]

    if not actual_events.empty:
        print(
            actual_events[display_columns]
            .to_string(index=False)
        )

    # --------------------------------------------------------
    # 11. FEATURE IMPORTANCE
    # --------------------------------------------------------

    print("\nSPIKE CLASSIFIER FEATURE IMPORTANCE")
    print("-" * 65)

    importance = pd.DataFrame({
        "Feature": FEATURE_COLUMNS,
        "Importance": final_model.feature_importances_
    })

    importance = importance.sort_values(
        "Importance", ascending=False
    )

    print(importance.round(6).to_string(index=False))

    # --------------------------------------------------------
    # 12. SAVE EXPERIMENTAL RESULTS
    # --------------------------------------------------------

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    test.to_csv(OUTPUT_PATH, index=False)

    print("\nSaved 2026 spike detection results:")
    print(OUTPUT_PATH)

    print("\nIMPORTANT:")
    print(
        "This is an experimental classifier, not a replacement "
        "for the existing soil-moisture regression model."
    )

    print(
        "The classification threshold was selected using historical "
        "validation data, not the 2026 evaluation labels."
    )

    print(
        "Only 12 actual 2026 spike events are available, so interpret "
        "classification metrics cautiously."
    )

    print("\nSPIKE DETECTION EXPERIMENT COMPLETED")
    print("=" * 75)


if __name__ == "__main__":
    main()
