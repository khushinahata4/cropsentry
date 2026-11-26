
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# ============================================================
# 1. PROJECT PATHS
# ============================================================

ROOT_DIR = Path(__file__).resolve().parents[3]

TRAINING_DATA_PATH = (
    ROOT_DIR
    / "environmental_model"
    / "preprocessing"
    / "era5land_soil_moisture_training_data.csv"
)

COMPARISON_PATH = (
    ROOT_DIR
    / "environmental_model"
    / "training"
    / "era5land_spike_aware_comparison.csv"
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


# ============================================================
# 2. LOAD MODELS AND DATASETS
# ============================================================

print("\n" + "=" * 75)
print("CROPSENTRY - SPIKE-AWARE MODEL DEEP ANALYSIS")
print("=" * 75)

print("\nLoading models and datasets...")

training_data = pd.read_csv(TRAINING_DATA_PATH)
comparison_dates = pd.read_csv(COMPARISON_PATH)

original_model = joblib.load(ORIGINAL_MODEL_PATH)
experimental_model = joblib.load(EXPERIMENTAL_MODEL_PATH)

training_data["date"] = pd.to_datetime(
    training_data["date"]
)

training_data["target_date"] = pd.to_datetime(
    training_data["target_date"]
)

comparison_dates["target_date"] = pd.to_datetime(
    comparison_dates["target_date"]
)

print("Training records:", len(training_data))
print("Comparison records:", len(comparison_dates))
print("Original model loaded.")
print("Experimental model loaded.")


# ============================================================
# 3. CREATE THE 14 MODEL FEATURES
# ============================================================

print("\nPreparing experimental model features...")

surface = "soil_moisture_0_to_7cm (m³/m³)"

required_columns = [
    surface,
    "PRECTOTCORR",
    "target_next_day",
    "date",
    "target_date"
]

missing_columns = [
    column
    for column in required_columns
    if column not in training_data.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required training columns: {missing_columns}"
    )

data = training_data.copy()

data = data.sort_values("date").reset_index(drop=True)

# Two-day rainfall total available at the end of input day.
data["rainfall_2day_total"] = (
    data["PRECTOTCORR"]
    + data["PRECTOTCORR"].shift(1)
)

# One-day surface moisture change available at input time.
data["surface_moisture_change_1day"] = (
    data[surface].diff()
)

# Remove rows without sufficient previous-day information.
data = data.dropna(
    subset=[
        "rainfall_2day_total",
        "surface_moisture_change_1day"
    ]
).copy()

# Use the exact feature order expected by the saved models.
experimental_features = list(
    experimental_model.feature_names_in_
)

original_features = list(
    original_model.feature_names_in_
)

if len(experimental_features) != 14:
    raise ValueError(
        "Expected 14 experimental features, but found "
        f"{len(experimental_features)}."
    )

missing_features = [
    feature
    for feature in experimental_features
    if feature not in data.columns
]

if missing_features:
    raise ValueError(
        f"Missing experimental features: {missing_features}"
    )

X_all = data[experimental_features]

if X_all.isna().any().any():
    raise ValueError(
        "Missing values found in experimental features."
    )

print("Experimental features:", len(experimental_features))


# ============================================================
# 4. ALIGN THE TEST RECORDS
# ============================================================

print("\nAligning test records...")

test_dates = comparison_dates[
    ["target_date"]
].drop_duplicates()

analysis_data = data.merge(
    test_dates,
    on="target_date",
    how="inner",
    validate="one_to_one"
)

analysis_data = analysis_data.sort_values(
    "target_date"
).reset_index(drop=True)

if len(analysis_data) != len(test_dates):
    raise ValueError(
        "Some comparison dates could not be matched "
        "with the training data."
    )

if len(analysis_data) != len(comparison_dates):
    raise ValueError(
        "Duplicate or unmatched test dates detected."
    )

X_test = analysis_data[experimental_features]

X_original = analysis_data[original_features]

y_actual = analysis_data["target_next_day"].to_numpy()

# Persistence baseline: tomorrow's moisture is assumed
# to equal today's surface moisture.
y_baseline = analysis_data[surface].to_numpy()

# Generate predictions independently using both saved models.
y_original = original_model.predict(X_original)

y_experimental = experimental_model.predict(X_test)

print("Matched test records:", len(analysis_data))
print(
    "Test target period:",
    analysis_data["target_date"].min().date(),
    "to",
    analysis_data["target_date"].max().date()
)


# ============================================================
# 5. CREATE A CLEAN COMPARISON DATAFRAME
# ============================================================

comparison = pd.DataFrame({
    "target_date": analysis_data["target_date"].values,
    "actual_moisture": y_actual,
    "original_prediction": y_original,
    "experimental_prediction": y_experimental,
    "persistence_prediction": y_baseline
})

comparison["original_error"] = (
    comparison["original_prediction"]
    - comparison["actual_moisture"]
)

comparison["experimental_error"] = (
    comparison["experimental_prediction"]
    - comparison["actual_moisture"]
)

comparison["original_absolute_error"] = (
    comparison["original_error"].abs()
)

comparison["experimental_absolute_error"] = (
    comparison["experimental_error"].abs()
)

comparison["error_improvement"] = (
    comparison["original_absolute_error"]
    - comparison["experimental_absolute_error"]
)

# Actual change from input-day moisture to next-day moisture.
comparison["target_moisture_change"] = (
    comparison["actual_moisture"]
    - y_baseline
)

# Spike threshold: increase of at least 0.05 m³/m³.
comparison["event_type"] = np.where(
    comparison["target_moisture_change"] >= 0.05,
    "Spike",
    "Non-spike"
)


# ============================================================
# 6. MODEL FEATURE IMPORTANCE
# ============================================================

print("\n" + "=" * 75)
print("MODEL FEATURE IMPORTANCE")
print("=" * 75)

feature_importance = pd.DataFrame({
    "feature": experimental_features,
    "importance": experimental_model.feature_importances_
})

feature_importance["importance_percent"] = (
    feature_importance["importance"] * 100
)

feature_importance = feature_importance.sort_values(
    "importance",
    ascending=False
)

print(
    feature_importance.to_string(
        index=False,
        formatters={
            "importance": "{:.6f}".format,
            "importance_percent": "{:.3f}".format
        }
    )
)

feature_importance.to_csv(
    OUTPUT_DIR / "era5land_spike_aware_feature_importance.csv",
    index=False
)


# ============================================================
# 7. PERMUTATION IMPORTANCE
# ============================================================

print("\n" + "=" * 75)
print("PERMUTATION IMPORTANCE ON TEST DATA")
print("=" * 75)

print(
    "This measures how much test MAE changes when "
    "a feature is shuffled."
)

permutation = permutation_importance(
    experimental_model,
    X_test,
    y_actual,
    scoring="neg_mean_absolute_error",
    n_repeats=10,
    random_state=42,
    n_jobs=-1
)

permutation_results = pd.DataFrame({
    "feature": experimental_features,
    "importance_mean": permutation.importances_mean,
    "importance_std": permutation.importances_std
})

permutation_results = permutation_results.sort_values(
    "importance_mean",
    ascending=False
)

print(
    permutation_results.to_string(
        index=False,
        formatters={
            "importance_mean": "{:.6f}".format,
            "importance_std": "{:.6f}".format
        }
    )
)

permutation_results.to_csv(
    OUTPUT_DIR / "era5land_spike_aware_permutation_importance.csv",
    index=False
)


# ============================================================
# 8. OVERALL PREDICTION ERROR ANALYSIS
# ============================================================

print("\n" + "=" * 75)
print("PREDICTION ERROR ANALYSIS")
print("=" * 75)

original_mae = mean_absolute_error(
    y_actual,
    y_original
)

experimental_mae = mean_absolute_error(
    y_actual,
    y_experimental
)

baseline_mae = mean_absolute_error(
    y_actual,
    y_baseline
)

original_rmse = np.sqrt(
    mean_squared_error(y_actual, y_original)
)

experimental_rmse = np.sqrt(
    mean_squared_error(y_actual, y_experimental)
)

baseline_rmse = np.sqrt(
    mean_squared_error(y_actual, y_baseline)
)

experimental_r2 = r2_score(
    y_actual,
    y_experimental
)

print("\nOVERALL TEST PERFORMANCE")

print(f"Original model MAE:      {original_mae:.6f}")
print(f"Experimental model MAE:  {experimental_mae:.6f}")
print(f"Persistence MAE:         {baseline_mae:.6f}")

print(f"\nOriginal model RMSE:     {original_rmse:.6f}")
print(f"Experimental model RMSE: {experimental_rmse:.6f}")
print(f"Persistence RMSE:        {baseline_rmse:.6f}")

print(f"\nExperimental model R2:   {experimental_r2:.6f}")

print(
    "\nExperimental MAE improvement over original:",
    round(
        (original_mae - experimental_mae)
        / original_mae * 100,
        2
    ),
    "%"
)

experimental_bias = np.mean(
    y_experimental - y_actual
)

original_bias = np.mean(
    y_original - y_actual
)

experimental_abs_errors = np.abs(
    y_experimental - y_actual
)

print("\nExperimental model bias:", round(experimental_bias, 6))
print("Original model bias:", round(original_bias, 6))

print(
    "Experimental median absolute error:",
    round(np.median(experimental_abs_errors), 6)
)

print(
    "Experimental 90th percentile absolute error:",
    round(np.percentile(experimental_abs_errors, 90), 6)
)

print(
    "Experimental maximum absolute error:",
    round(np.max(experimental_abs_errors), 6)
)

comparison["prediction_direction"] = np.where(
    comparison["experimental_error"] > 0,
    "Overprediction",
    "Underprediction"
)

print("\nPrediction direction:")
print(
    comparison["prediction_direction"].value_counts()
)


# ============================================================
# 9. IMPROVEMENT CONSISTENCY
# ============================================================

print("\n" + "=" * 75)
print("IMPROVEMENT CONSISTENCY")
print("=" * 75)

improved = (
    comparison["error_improvement"] > 0
).sum()

worsened = (
    comparison["error_improvement"] < 0
).sum()

unchanged = (
    comparison["error_improvement"] == 0
).sum()

total = len(comparison)

print("Records improved:", improved)
print("Records worsened:", worsened)
print("Records unchanged:", unchanged)

print(
    "Percentage improved:",
    round(improved / total * 100, 2),
    "%"
)

print(
    "Percentage worsened:",
    round(worsened / total * 100, 2),
    "%"
)


# ============================================================
# 10. SPIKE EVENT ERROR ANALYSIS
# ============================================================

print("\n" + "=" * 75)
print("SPIKE EVENT ERROR ANALYSIS")
print("=" * 75)

spikes = comparison[
    comparison["event_type"] == "Spike"
].copy()

non_spikes = comparison[
    comparison["event_type"] == "Non-spike"
].copy()

print("Total test records:", len(comparison))
print("Total test spike events:", len(spikes))
print("Total non-spike records:", len(non_spikes))

if len(spikes) > 0:

    spike_original_mae = mean_absolute_error(
        spikes["actual_moisture"],
        spikes["original_prediction"]
    )

    spike_experimental_mae = mean_absolute_error(
        spikes["actual_moisture"],
        spikes["experimental_prediction"]
    )

    spike_baseline_mae = mean_absolute_error(
        spikes["actual_moisture"],
        spikes["persistence_prediction"]
    )

    print("\nSPIKE-DAY MAE")
    print(f"Original model:     {spike_original_mae:.6f}")
    print(f"Experimental model: {spike_experimental_mae:.6f}")
    print(f"Persistence:        {spike_baseline_mae:.6f}")

    print(
        "\nAverage actual moisture increase:",
        round(
            spikes["target_moisture_change"].mean(),
            6
        )
    )

    print(
        "Average experimental prediction error:",
        round(
            spikes["experimental_error"].mean(),
            6
        )
    )

    spike_improved = (
        spikes["error_improvement"] > 0
    ).sum()

    spike_worsened = (
        spikes["error_improvement"] < 0
    ).sum()

    print("\nSpike events improved:", spike_improved)
    print("Spike events worsened:", spike_worsened)

    spikes.to_csv(
        OUTPUT_DIR / "era5land_spike_aware_spike_errors.csv",
        index=False
    )

else:
    print("No spike events found in the test period.")


# ============================================================
# 11. NON-SPIKE EVENT ERROR ANALYSIS
# ============================================================

print("\n" + "=" * 75)
print("NON-SPIKE EVENT ERROR ANALYSIS")
print("=" * 75)

if len(non_spikes) > 0:

    print(
        "Original model MAE:",
        round(
            mean_absolute_error(
                non_spikes["actual_moisture"],
                non_spikes["original_prediction"]
            ),
            6
        )
    )

    print(
        "Experimental model MAE:",
        round(
            mean_absolute_error(
                non_spikes["actual_moisture"],
                non_spikes["experimental_prediction"]
            ),
            6
        )
    )

    print(
        "Persistence MAE:",
        round(
            mean_absolute_error(
                non_spikes["actual_moisture"],
                non_spikes["persistence_prediction"]
            ),
            6
        )
    )


# ============================================================
# 12. TEN WORST EXPERIMENTAL PREDICTIONS
# ============================================================

print("\n" + "=" * 75)
print("10 WORST EXPERIMENTAL PREDICTIONS")
print("=" * 75)

worst_predictions = comparison.nlargest(
    10,
    "experimental_absolute_error"
)

columns_to_display = [
    "target_date",
    "actual_moisture",
    "experimental_prediction",
    "experimental_absolute_error",
    "target_moisture_change",
    "event_type"
]

print(
    worst_predictions[columns_to_display].to_string(
        index=False,
        formatters={
            "actual_moisture": "{:.6f}".format,
            "experimental_prediction": "{:.6f}".format,
            "experimental_absolute_error": "{:.6f}".format,
            "target_moisture_change": "{:.6f}".format
        }
    )
)

worst_predictions.to_csv(
    OUTPUT_DIR / "era5land_spike_aware_worst_predictions.csv",
    index=False
)


# ============================================================
# 13. SAVE COMPLETE ANALYSIS
# ============================================================

comparison.to_csv(
    OUTPUT_DIR / "era5land_spike_aware_deep_analysis.csv",
    index=False
)

print("\n" + "=" * 75)
print("DEEP ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 75)

print("\nGenerated files:")

print(
    OUTPUT_DIR / "era5land_spike_aware_feature_importance.csv"
)

print(
    OUTPUT_DIR / "era5land_spike_aware_permutation_importance.csv"
)

print(
    OUTPUT_DIR / "era5land_spike_aware_spike_errors.csv"
)

print(
    OUTPUT_DIR / "era5land_spike_aware_worst_predictions.csv"
)

print(
    OUTPUT_DIR / "era5land_spike_aware_deep_analysis.csv"
)

print("\nOriginal model remains unchanged.")
print("Experimental model remains saved separately.")
