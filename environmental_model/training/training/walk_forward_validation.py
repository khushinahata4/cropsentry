
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.base import clone
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# ============================================================
# 1. PROJECT PATHS
# ============================================================

ROOT_DIR = Path(__file__).resolve().parents[3]

DATA_PATH = (
    ROOT_DIR
    / "environmental_model"
    / "preprocessing"
    / "era5land_soil_moisture_training_data.csv"
)

ORIGINAL_MODEL_PATH = (
    ROOT_DIR
    / "environmental_model"
    / "saved_model"
    / "era5land_soil_moisture_model.pkl"
)

EXPERIMENTAL_MODEL_PATH = (
    ROOT_DIR
    / "environmental_model"
    / "saved_model"
    / "era5land_spike_aware_experimental.pkl"
)

OUTPUT_DIR = (
    ROOT_DIR
    / "environmental_model"
    / "training"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SPIKE_THRESHOLD = 0.05

NUMBER_OF_SPLITS = 5
TEST_SIZE = 365


# ============================================================
# 2. METRIC FUNCTION
# ============================================================

def calculate_metrics(actual, predicted):

    mae = mean_absolute_error(actual, predicted)

    rmse = np.sqrt(
        mean_squared_error(actual, predicted)
    )

    r2 = r2_score(actual, predicted)

    bias = np.mean(
        predicted - actual
    )

    return {
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2,
        "Bias": bias
    }


# ============================================================
# 3. LOAD DATA AND SAVED MODELS
# ============================================================

print("\n" + "=" * 75)
print("CROPSENTRY - WALK-FORWARD VALIDATION")
print("=" * 75)

print("\nLoading training dataset and saved models...")

data = pd.read_csv(DATA_PATH)

data["date"] = pd.to_datetime(data["date"])
data["target_date"] = pd.to_datetime(data["target_date"])

original_saved_model = joblib.load(
    ORIGINAL_MODEL_PATH
)

experimental_saved_model = joblib.load(
    EXPERIMENTAL_MODEL_PATH
)

original_features = list(
    original_saved_model.feature_names_in_
)

experimental_features = list(
    experimental_saved_model.feature_names_in_
)

print("Original model features:", len(original_features))
print("Experimental model features:", len(experimental_features))
print("Original records:", len(data))


# ============================================================
# 4. CREATE EXPERIMENTAL FEATURES
# ============================================================

print("\nCreating additional experimental features...")

surface = "soil_moisture_0_to_7cm (m³/m³)"

data = data.sort_values(
    "date"
).reset_index(drop=True)

data["rainfall_2day_total"] = (
    data["PRECTOTCORR"]
    + data["PRECTOTCORR"].shift(1)
)

data["surface_moisture_change_1day"] = (
    data[surface].diff()
)

data = data.dropna(
    subset=experimental_features
).copy()

data = data.sort_values(
    "target_date"
).reset_index(drop=True)

if data[experimental_features].isna().any().any():
    raise ValueError(
        "Missing values found in experimental features."
    )

if data[original_features].isna().any().any():
    raise ValueError(
        "Missing values found in original features."
    )

print("Records after feature preparation:", len(data))


# ============================================================
# 5. PREPARE FEATURES AND TARGET
# ============================================================

X_original = data[original_features]

X_experimental = data[experimental_features]

y = data["target_next_day"].to_numpy()

# Persistence baseline:
# Predict next-day moisture using current-day moisture.
y_baseline = data[surface].to_numpy()

target_dates = data["target_date"].to_numpy()

# Actual next-day change from input-day moisture.
moisture_change = (
    data["target_next_day"] - data[surface]
).to_numpy()

event_type = np.where(
    moisture_change >= SPIKE_THRESHOLD,
    "Spike",
    "Non-spike"
)

print("Original feature matrix:", X_original.shape)
print("Experimental feature matrix:", X_experimental.shape)


# ============================================================
# 6. CREATE CHRONOLOGICAL FOLDS
# ============================================================

print("\n" + "=" * 75)
print("CHRONOLOGICAL VALIDATION CONFIGURATION")
print("=" * 75)

if len(data) <= NUMBER_OF_SPLITS * TEST_SIZE:
    raise ValueError(
        "Not enough records for the requested walk-forward "
        "configuration. Reduce the number of splits or test size."
    )

splitter = TimeSeriesSplit(
    n_splits=NUMBER_OF_SPLITS,
    test_size=TEST_SIZE
)

fold_results = []
prediction_results = []

print("Number of folds:", NUMBER_OF_SPLITS)
print("Test records per fold:", TEST_SIZE)
print("Training strategy: Expanding chronological window")
print("Random model parameters: Cloned from saved models")


# ============================================================
# 7. RUN WALK-FORWARD VALIDATION
# ============================================================

for fold_number, (train_index, test_index) in enumerate(
    splitter.split(X_original),
    start=1
):

    print("\n" + "=" * 75)
    print(f"FOLD {fold_number}")
    print("=" * 75)

    X_train_original = X_original.iloc[train_index]
    X_test_original = X_original.iloc[test_index]

    X_train_experimental = X_experimental.iloc[train_index]
    X_test_experimental = X_experimental.iloc[test_index]

    y_train = y[train_index]
    y_test = y[test_index]

    y_test_baseline = y_baseline[test_index]

    fold_dates = target_dates[test_index]

    fold_changes = moisture_change[test_index]

    fold_events = event_type[test_index]

    print("Training records:", len(train_index))
    print("Testing records:", len(test_index))

    print(
        "Training period:",
        pd.Timestamp(target_dates[train_index[0]]).date(),
        "to",
        pd.Timestamp(target_dates[train_index[-1]]).date()
    )

    print(
        "Testing period:",
        pd.Timestamp(fold_dates[0]).date(),
        "to",
        pd.Timestamp(fold_dates[-1]).date()
    )

    # Clone the saved models' hyperparameters.
    # Each clone is newly fitted on this fold's training data.
    original_model = clone(
        original_saved_model
    )

    experimental_model = clone(
        experimental_saved_model
    )

    # Train models only on data preceding the test period.
    original_model.fit(
        X_train_original,
        y_train
    )

    experimental_model.fit(
        X_train_experimental,
        y_train
    )

    # Generate predictions for the future test period.
    original_predictions = original_model.predict(
        X_test_original
    )

    experimental_predictions = experimental_model.predict(
        X_test_experimental
    )

    # Calculate metrics.
    original_metrics = calculate_metrics(
        y_test,
        original_predictions
    )

    experimental_metrics = calculate_metrics(
        y_test,
        experimental_predictions
    )

    baseline_metrics = calculate_metrics(
        y_test,
        y_test_baseline
    )

    print("\nOVERALL PERFORMANCE")

    print(
        f"Original RF MAE:     {original_metrics['MAE']:.6f}"
    )

    print(
        f"Experimental RF MAE: {experimental_metrics['MAE']:.6f}"
    )

    print(
        f"Persistence MAE:     {baseline_metrics['MAE']:.6f}"
    )

    print(
        f"Original RF RMSE:     {original_metrics['RMSE']:.6f}"
    )

    print(
        f"Experimental RF RMSE: {experimental_metrics['RMSE']:.6f}"
    )

    print(
        f"Experimental RF R2:   {experimental_metrics['R2']:.6f}"
    )

    improvement = (
        (original_metrics["MAE"] - experimental_metrics["MAE"])
        / original_metrics["MAE"]
    ) * 100

    print(
        f"Experimental MAE improvement: {improvement:.2f}%"
    )

    # --------------------------------------------------------
    # SPIKE AND NON-SPIKE PERFORMANCE
    # --------------------------------------------------------

    spike_mask = fold_events == "Spike"
    non_spike_mask = fold_events == "Non-spike"

    spike_count = int(spike_mask.sum())
    non_spike_count = int(non_spike_mask.sum())

    print("\nEVENT DISTRIBUTION")
    print("Spike records:", spike_count)
    print("Non-spike records:", non_spike_count)

    spike_original_mae = np.nan
    spike_experimental_mae = np.nan
    non_spike_original_mae = np.nan
    non_spike_experimental_mae = np.nan

    if spike_count > 0:

        spike_original_mae = mean_absolute_error(
            y_test[spike_mask],
            original_predictions[spike_mask]
        )

        spike_experimental_mae = mean_absolute_error(
            y_test[spike_mask],
            experimental_predictions[spike_mask]
        )

        print("\nSPIKE PERFORMANCE")

        print(
            f"Original RF spike MAE: {spike_original_mae:.6f}"
        )

        print(
            f"Experimental RF spike MAE: {spike_experimental_mae:.6f}"
        )

    else:
        print("\nNo spike events in this fold.")

    if non_spike_count > 0:

        non_spike_original_mae = mean_absolute_error(
            y_test[non_spike_mask],
            original_predictions[non_spike_mask]
        )

        non_spike_experimental_mae = mean_absolute_error(
            y_test[non_spike_mask],
            experimental_predictions[non_spike_mask]
        )

        print("\nNON-SPIKE PERFORMANCE")

        print(
            f"Original RF non-spike MAE: "
            f"{non_spike_original_mae:.6f}"
        )

        print(
            f"Experimental RF non-spike MAE: "
            f"{non_spike_experimental_mae:.6f}"
        )

    # --------------------------------------------------------
    # SAVE FOLD METRICS
    # --------------------------------------------------------

    fold_results.append({
        "fold": fold_number,
        "train_records": len(train_index),
        "test_records": len(test_index),
        "train_start": pd.Timestamp(
            target_dates[train_index[0]]
        ),
        "train_end": pd.Timestamp(
            target_dates[train_index[-1]]
        ),
        "test_start": pd.Timestamp(fold_dates[0]),
        "test_end": pd.Timestamp(fold_dates[-1]),
        "spike_records": spike_count,
        "non_spike_records": non_spike_count,

        "original_MAE": original_metrics["MAE"],
        "experimental_MAE": experimental_metrics["MAE"],
        "persistence_MAE": baseline_metrics["MAE"],

        "original_RMSE": original_metrics["RMSE"],
        "experimental_RMSE": experimental_metrics["RMSE"],

        "original_R2": original_metrics["R2"],
        "experimental_R2": experimental_metrics["R2"],

        "original_bias": original_metrics["Bias"],
        "experimental_bias": experimental_metrics["Bias"],

        "spike_original_MAE": spike_original_mae,
        "spike_experimental_MAE": spike_experimental_mae,

        "non_spike_original_MAE": non_spike_original_mae,
        "non_spike_experimental_MAE": non_spike_experimental_mae,

        "MAE_improvement_percent": improvement
    })

    # --------------------------------------------------------
    # SAVE EVERY OUT-OF-FOLD PREDICTION
    # --------------------------------------------------------

    fold_predictions = pd.DataFrame({
        "fold": fold_number,
        "target_date": fold_dates,
        "actual_moisture": y_test,
        "original_prediction": original_predictions,
        "experimental_prediction": experimental_predictions,
        "persistence_prediction": y_test_baseline,
        "actual_moisture_change": fold_changes,
        "event_type": fold_events
    })

    fold_predictions["original_absolute_error"] = (
        fold_predictions["original_prediction"]
        - fold_predictions["actual_moisture"]
    ).abs()

    fold_predictions["experimental_absolute_error"] = (
        fold_predictions["experimental_prediction"]
        - fold_predictions["actual_moisture"]
    ).abs()

    fold_predictions["error_improvement"] = (
        fold_predictions["original_absolute_error"]
        - fold_predictions["experimental_absolute_error"]
    )

    prediction_results.append(
        fold_predictions
    )


# ============================================================
# 8. COMBINE ALL FOLD RESULTS
# ============================================================

print("\n" + "=" * 75)
print("COMBINING WALK-FORWARD RESULTS")
print("=" * 75)

fold_summary = pd.DataFrame(
    fold_results
)

all_predictions = pd.concat(
    prediction_results,
    ignore_index=True
)

fold_summary.to_csv(
    OUTPUT_DIR / "era5land_walk_forward_fold_metrics.csv",
    index=False
)

all_predictions.to_csv(
    OUTPUT_DIR / "era5land_walk_forward_predictions.csv",
    index=False
)

print("\nFOLD-WISE PERFORMANCE")

display_columns = [
    "fold",
    "test_start",
    "test_end",
    "spike_records",
    "original_MAE",
    "experimental_MAE",
    "persistence_MAE",
    "MAE_improvement_percent"
]

print(
    fold_summary[display_columns].to_string(
        index=False,
        formatters={
            "original_MAE": "{:.6f}".format,
            "experimental_MAE": "{:.6f}".format,
            "persistence_MAE": "{:.6f}".format,
            "MAE_improvement_percent": "{:.2f}".format
        }
    )
)


# ============================================================
# 9. COMBINED OUT-OF-FOLD PERFORMANCE
# ============================================================

print("\n" + "=" * 75)
print("COMBINED WALK-FORWARD PERFORMANCE")
print("=" * 75)

actual_all = all_predictions[
    "actual_moisture"
].to_numpy()

original_all = all_predictions[
    "original_prediction"
].to_numpy()

experimental_all = all_predictions[
    "experimental_prediction"
].to_numpy()

baseline_all = all_predictions[
    "persistence_prediction"
].to_numpy()

original_combined = calculate_metrics(
    actual_all,
    original_all
)

experimental_combined = calculate_metrics(
    actual_all,
    experimental_all
)

baseline_combined = calculate_metrics(
    actual_all,
    baseline_all
)

print("\nALL OUT-OF-FOLD RECORDS")

print(
    f"Original RF MAE:     {original_combined['MAE']:.6f}"
)

print(
    f"Experimental RF MAE: {experimental_combined['MAE']:.6f}"
)

print(
    f"Persistence MAE:     {baseline_combined['MAE']:.6f}"
)

print(
    f"Original RF RMSE:     {original_combined['RMSE']:.6f}"
)

print(
    f"Experimental RF RMSE: {experimental_combined['RMSE']:.6f}"
)

print(
    f"Original RF R2:       {original_combined['R2']:.6f}"
)

print(
    f"Experimental RF R2:   {experimental_combined['R2']:.6f}"
)

combined_improvement = (
    (
        original_combined["MAE"]
        - experimental_combined["MAE"]
    )
    / original_combined["MAE"]
) * 100

print(
    f"\nCombined MAE improvement: {combined_improvement:.2f}%"
)


# ============================================================
# 10. COMBINED SPIKE PERFORMANCE
# ============================================================

print("\n" + "=" * 75)
print("COMBINED SPIKE PERFORMANCE")
print("=" * 75)

spike_predictions = all_predictions[
    all_predictions["event_type"] == "Spike"
]

non_spike_predictions = all_predictions[
    all_predictions["event_type"] == "Non-spike"
]

print("Total spike events:", len(spike_predictions))
print("Total non-spike records:", len(non_spike_predictions))

if len(spike_predictions) > 0:

    print(
        "Original spike MAE:",
        round(
            mean_absolute_error(
                spike_predictions["actual_moisture"],
                spike_predictions["original_prediction"]
            ),
            6
        )
    )

    print(
        "Experimental spike MAE:",
        round(
            mean_absolute_error(
                spike_predictions["actual_moisture"],
                spike_predictions["experimental_prediction"]
            ),
            6
        )
    )

if len(non_spike_predictions) > 0:

    print(
        "\nOriginal non-spike MAE:",
        round(
            mean_absolute_error(
                non_spike_predictions["actual_moisture"],
                non_spike_predictions["original_prediction"]
            ),
            6
        )
    )

    print(
        "Experimental non-spike MAE:",
        round(
            mean_absolute_error(
                non_spike_predictions["actual_moisture"],
                non_spike_predictions["experimental_prediction"]
            ),
            6
        )
    )


# ============================================================
# 11. IMPROVEMENT CONSISTENCY
# ============================================================

print("\n" + "=" * 75)
print("OUT-OF-FOLD IMPROVEMENT CONSISTENCY")
print("=" * 75)

improved = (
    all_predictions["error_improvement"] > 0
).sum()

worsened = (
    all_predictions["error_improvement"] < 0
).sum()

unchanged = (
    all_predictions["error_improvement"] == 0
).sum()

print("Records improved:", improved)
print("Records worsened:", worsened)
print("Records unchanged:", unchanged)

print(
    "Percentage improved:",
    round(improved / len(all_predictions) * 100, 2),
    "%"
)


# ============================================================
# 12. SAVE FINAL SUMMARY
# ============================================================

summary = pd.DataFrame([
    {
        "model": "Original Random Forest",
        **original_combined
    },
    {
        "model": "Spike-aware Random Forest",
        **experimental_combined
    },
    {
        "model": "Persistence baseline",
        **baseline_combined
    }
])

summary.to_csv(
    OUTPUT_DIR / "era5land_walk_forward_summary.csv",
    index=False
)

print("\n" + "=" * 75)
print("WALK-FORWARD VALIDATION COMPLETED")
print("=" * 75)

print("\nGenerated files:")

print(
    OUTPUT_DIR / "era5land_walk_forward_fold_metrics.csv"
)

print(
    OUTPUT_DIR / "era5land_walk_forward_predictions.csv"
)

print(
    OUTPUT_DIR / "era5land_walk_forward_summary.csv"
)

print("\nBoth saved models remain unchanged.")
print("Each validation fold used newly trained model copies.")
