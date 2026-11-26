
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.base import clone
from sklearn.metrics import mean_absolute_error, mean_squared_error


print("=" * 75)
print("CROPSENTRY - SPIKE-AWARE RANDOM FOREST EXPERIMENT")
print("=" * 75)


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[3]

TRAIN_FILE = (
    ROOT / "environmental_model" / "preprocessing"
    / "era5land_soil_moisture_training_data.csv"
)

ENVIRONMENT_FILE = (
    ROOT / "environmental_model" / "preprocessing"
    / "combined_era5land_environmental_data.csv"
)

MODEL_FILE = (
    ROOT / "environmental_model" / "saved_model"
    / "era5land_soil_moisture_model.pkl"
)

PREDICTION_FILE = (
    ROOT / "environmental_model" / "training"
    / "era5land_test_predictions.csv"
)

OUTPUT_DIR = ROOT / "environmental_model" / "training"

EXPERIMENTAL_MODEL_FILE = (
    ROOT / "environmental_model" / "saved_model"
    / "era5land_spike_aware_experimental.pkl"
)


# --------------------------------------------------
# 2. LOAD DATA AND ORIGINAL MODEL
# --------------------------------------------------

print("\nLoading training data and existing model...")

training_df = pd.read_csv(TRAIN_FILE)

environment = pd.read_csv(ENVIRONMENT_FILE)

original_predictions = pd.read_csv(PREDICTION_FILE)

training_df["date"] = pd.to_datetime(
    training_df["date"]
)

training_df["target_date"] = pd.to_datetime(
    training_df["target_date"]
)

environment["date"] = pd.to_datetime(
    environment["date"]
)

original_predictions["date"] = pd.to_datetime(
    original_predictions["date"]
)

original_predictions["target_date"] = pd.to_datetime(
    original_predictions["target_date"]
)

training_df = training_df.sort_values(
    "date"
).reset_index(drop=True)

environment = environment.sort_values(
    "date"
).reset_index(drop=True)

original_predictions = original_predictions.sort_values(
    "target_date"
).reset_index(drop=True)

original_model = joblib.load(MODEL_FILE)

if not hasattr(original_model, "feature_names_in_"):
    raise ValueError(
        "Original model does not contain feature_names_in_."
    )

base_features = list(
    original_model.feature_names_in_
)

print("Original model features:", len(base_features))


# --------------------------------------------------
# 3. DEFINE SOIL MOISTURE COLUMN
# --------------------------------------------------

surface = "soil_moisture_0_to_7cm (m³/m³)"

if surface not in environment.columns:
    raise ValueError(
        f"Missing soil moisture column: {surface}"
    )


# --------------------------------------------------
# 4. CREATE ADDITIONAL FEATURES
# --------------------------------------------------

print("\nCreating additional features...")

# Previous day's rainfall
environment["previous_day_rainfall"] = (
    environment["PRECTOTCORR"].shift(1)
)

# Previous day's surface soil moisture
environment["previous_day_surface_moisture"] = (
    environment[surface].shift(1)
)

# Current day rainfall + previous day rainfall
environment["rainfall_2day_total"] = (
    environment["PRECTOTCORR"]
    + environment["previous_day_rainfall"]
)

# Current day surface moisture - previous day surface moisture
environment["surface_moisture_change_1day"] = (
    environment[surface]
    - environment["previous_day_surface_moisture"]
)

extra_features = [
    "rainfall_2day_total",
    "surface_moisture_change_1day"
]

features = base_features + extra_features

feature_data = environment[
    ["date"] + extra_features
].copy()

# Merge with original training dataset
data = training_df.merge(
    feature_data,
    on="date",
    how="left",
    validate="one_to_one"
)

print("Total original records:", len(data))
print("Original features:", len(base_features))
print("Additional features:", len(extra_features))
print("Total experimental features:", len(features))


# --------------------------------------------------
# 5. CREATE ACTUAL SPIKE LABELS FOR EVALUATION
# --------------------------------------------------

# This is used only to categorize actual outcomes.
# It is NOT used as a model input.

environment["target_moisture_change"] = (
    environment[surface].diff()
)

spike_labels = environment[
    ["date", "target_moisture_change"]
].copy()

spike_labels = spike_labels.rename(
    columns={"date": "target_date"}
)


# --------------------------------------------------
# 6. CHRONOLOGICAL TRAIN / VALIDATION / TEST SPLIT
# --------------------------------------------------

print("\n" + "=" * 75)
print("CHRONOLOGICAL DATA SPLIT")
print("=" * 75)

n = len(data)

train_end = int(n * 0.70)

validation_end = int(n * 0.80)

# Split BEFORE removing rows with unavailable features.
# This preserves the original chronological boundaries.

train_df = data.iloc[:train_end].copy()

validation_df = data.iloc[
    train_end:validation_end
].copy()

test_df = data.iloc[
    validation_end:
].copy()

# Remove rows with missing engineered features
# independently inside each partition.

train_df = train_df.dropna(
    subset=features + ["target_next_day"]
)

validation_df = validation_df.dropna(
    subset=features + ["target_next_day"]
)

test_df = test_df.dropna(
    subset=features + ["target_next_day"]
)

X_train = train_df[features]
y_train = train_df["target_next_day"]

X_validation = validation_df[features]
y_validation = validation_df["target_next_day"]

X_test = test_df[features]
y_test = test_df["target_next_day"]

print("Training records:", len(X_train))
print("Validation records:", len(X_validation))
print("Testing records:", len(X_test))

print(
    "Training target period:",
    train_df["target_date"].min(),
    "to",
    train_df["target_date"].max()
)

print(
    "Validation target period:",
    validation_df["target_date"].min(),
    "to",
    validation_df["target_date"].max()
)

print(
    "Test target period:",
    test_df["target_date"].min(),
    "to",
    test_df["target_date"].max()
)


# --------------------------------------------------
# 7. EVALUATION FUNCTION
# --------------------------------------------------

def evaluate(group, prediction_column):

    actual = group["actual_soil_moisture"]

    predicted = group[prediction_column]

    mae = mean_absolute_error(
        actual,
        predicted
    )

    rmse = np.sqrt(
        mean_squared_error(
            actual,
            predicted
        )
    )

    return {
        "records": len(group),
        "MAE": mae,
        "RMSE": rmse
    }


def print_model_metrics(group, models):

    for name, column in models:

        if len(group) == 0:
            continue

        metrics = evaluate(
            group,
            column
        )

        print(
            f"{name}: "
            f"MAE={metrics['MAE']:.6f}, "
            f"RMSE={metrics['RMSE']:.6f}"
        )


# --------------------------------------------------
# 8. TRAIN EXPERIMENTAL RANDOM FOREST
# --------------------------------------------------

print("\n" + "=" * 75)
print("TRAINING EXPERIMENTAL RANDOM FOREST")
print("=" * 75)

# Clone the existing model configuration.
# This does not modify the original saved model.

experimental_model = clone(original_model)

experimental_model.fit(
    X_train,
    y_train
)

print("Experimental model training completed.")


# --------------------------------------------------
# 9. VALIDATION PERFORMANCE
# --------------------------------------------------

print("\n" + "=" * 75)
print("VALIDATION PERFORMANCE")
print("=" * 75)

# Original saved model predictions
original_val_predictions = original_model.predict(
    validation_df[base_features]
)

# Experimental model predictions
experimental_val_predictions = experimental_model.predict(
    X_validation
)

validation_comparison = pd.DataFrame({

    "target_date": validation_df[
        "target_date"
    ].to_numpy(),

    "actual_soil_moisture": y_validation.to_numpy(),

    "original_prediction": original_val_predictions,

    "experimental_prediction": experimental_val_predictions,

    # Persistence predicts tomorrow using today's moisture
    "persistence_prediction": validation_df[
        surface
    ].to_numpy()

})

validation_comparison["target_date"] = pd.to_datetime(
    validation_comparison["target_date"]
)

# Add actual spike labels for evaluation only
validation_comparison = validation_comparison.merge(
    spike_labels,
    on="target_date",
    how="left",
    validate="one_to_one"
)

validation_comparison["event_type"] = np.where(
    validation_comparison["target_moisture_change"] >= 0.05,
    "Spike",
    "Non-spike"
)

validation_models = [
    ("Original Random Forest", "original_prediction"),
    ("Spike-aware Random Forest", "experimental_prediction"),
    ("Persistence baseline", "persistence_prediction")
]

print("\nALL VALIDATION DAYS")

print("Records:", len(validation_comparison))

print_model_metrics(
    validation_comparison,
    validation_models
)

for event in ["Spike", "Non-spike"]:

    group = validation_comparison[
        validation_comparison["event_type"] == event
    ]

    print(f"\n{event.upper()} DAYS")

    print("Records:", len(group))

    if len(group) == 0:
        print("No records available.")
        continue

    print_model_metrics(
        group,
        validation_models
    )


# --------------------------------------------------
# 10. GENERATE TEST PREDICTIONS
# --------------------------------------------------

print("\n" + "=" * 75)
print("GENERATING FINAL TEST COMPARISON")
print("=" * 75)

experimental_predictions = experimental_model.predict(
    X_test
)

# Match original saved-model predictions by target date

comparison = pd.DataFrame({

    "target_date": test_df[
        "target_date"
    ].to_numpy(),

    "actual_soil_moisture": y_test.to_numpy(),

    "experimental_prediction": experimental_predictions

})

comparison["target_date"] = pd.to_datetime(
    comparison["target_date"]
)

comparison = comparison.merge(
    original_predictions[
        [
            "target_date",
            "predicted_soil_moisture",
            "persistence_prediction"
        ]
    ],
    on="target_date",
    how="left",
    validate="one_to_one"
)

if comparison[
    "predicted_soil_moisture"
].isna().any():

    raise ValueError(
        "Some original predictions could not be matched."
    )

if len(comparison) != len(test_df):

    raise ValueError(
        "Test comparison record count mismatch."
    )

print(
    "Successfully matched test records:",
    len(comparison)
)


# --------------------------------------------------
# 11. ADD TEST SPIKE LABELS
# --------------------------------------------------

comparison = comparison.merge(
    spike_labels,
    on="target_date",
    how="left",
    validate="one_to_one"
)

comparison["event_type"] = np.where(
    comparison["target_moisture_change"] >= 0.05,
    "Spike",
    "Non-spike"
)


# --------------------------------------------------
# 12. OVERALL TEST PERFORMANCE
# --------------------------------------------------

print("\n" + "=" * 75)
print("OVERALL TEST PERFORMANCE")
print("=" * 75)

test_models = [
    ("Original Random Forest", "predicted_soil_moisture"),
    ("Spike-aware Random Forest", "experimental_prediction"),
    ("Persistence baseline", "persistence_prediction")
]

print("Total test records:", len(comparison))

print_model_metrics(
    comparison,
    test_models
)


# --------------------------------------------------
# 13. SPIKE VS NON-SPIKE TEST PERFORMANCE
# --------------------------------------------------

print("\n" + "=" * 75)
print("SPIKE VS NON-SPIKE PERFORMANCE")
print("=" * 75)

for event in ["Spike", "Non-spike"]:

    group = comparison[
        comparison["event_type"] == event
    ]

    print(f"\n{event.upper()} DAYS")

    print("Records:", len(group))

    if len(group) == 0:
        print("No records available.")
        continue

    print_model_metrics(
        group,
        test_models
    )


# --------------------------------------------------
# 14. COMPARE TEST PREDICTION ERRORS
# --------------------------------------------------

comparison["original_absolute_error"] = (
    comparison["actual_soil_moisture"]
    - comparison["predicted_soil_moisture"]
).abs()

comparison["experimental_absolute_error"] = (
    comparison["actual_soil_moisture"]
    - comparison["experimental_prediction"]
).abs()

comparison["MAE_improvement"] = (
    comparison["original_absolute_error"]
    - comparison["experimental_absolute_error"]
)

print("\n" + "=" * 75)
print("SPIKE EVENT PREDICTION COMPARISON")
print("=" * 75)

spikes = comparison[
    comparison["event_type"] == "Spike"
]

print("Spike events:", len(spikes))

if len(spikes) > 0:

    original_spike_mae = (
        spikes["original_absolute_error"].mean()
    )

    experimental_spike_mae = (
        spikes["experimental_absolute_error"].mean()
    )

    average_error_reduction = (
        spikes["MAE_improvement"].mean()
    )

    print(
        "Original spike MAE:",
        round(original_spike_mae, 6)
    )

    print(
        "Experimental spike MAE:",
        round(experimental_spike_mae, 6)
    )

    print(
        "Average absolute-error reduction:",
        round(average_error_reduction, 6)
    )


# --------------------------------------------------
# 15. SAVE EXPERIMENTAL RESULTS
# --------------------------------------------------

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

comparison_file = (
    OUTPUT_DIR / "era5land_spike_aware_comparison.csv"
)

validation_file = (
    OUTPUT_DIR / "era5land_spike_aware_validation.csv"
)

comparison.to_csv(
    comparison_file,
    index=False
)

validation_comparison.to_csv(
    validation_file,
    index=False
)

# Save separately. Do not overwrite the original model.
joblib.dump(
    experimental_model,
    EXPERIMENTAL_MODEL_FILE
)

print("\n" + "=" * 75)
print("EXPERIMENT FILES SAVED")
print("=" * 75)

print("\nTest comparison:")
print(comparison_file)

print("\nValidation comparison:")
print(validation_file)

print("\nExperimental model:")
print(EXPERIMENTAL_MODEL_FILE)

print("\nOriginal model remains unchanged.")

print("\n" + "=" * 75)
print("CROPSENTRY SPIKE-AWARE EXPERIMENT COMPLETED")
print("=" * 75)
