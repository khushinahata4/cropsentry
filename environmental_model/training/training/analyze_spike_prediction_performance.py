
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error

print("=" * 70)
print("CROPSENTRY - MODEL PERFORMANCE ON MOISTURE SPIKE DAYS")
print("=" * 70)

ROOT = Path(__file__).resolve().parents[3]

DATA_FILE = (
    ROOT / "environmental_model" / "preprocessing"
    / "combined_era5land_environmental_data.csv"
)

PREDICTION_FILE = (
    ROOT / "environmental_model" / "training"
    / "era5land_test_predictions.csv"
)

OUTPUT_FILE = (
    ROOT / "environmental_model" / "training"
    / "era5land_spike_prediction_performance.csv"
)

# Load actual environmental data
df = pd.read_csv(DATA_FILE)
df["date"] = pd.to_datetime(df["date"])
df = df.sort_values("date").reset_index(drop=True)

moisture_col = "soil_moisture_0_to_7cm (m³/m³)"

# Identify actual moisture spikes
df["moisture_change"] = df[moisture_col].diff()

df["event_type"] = np.where(
    df["moisture_change"] >= 0.05,
    "Spike",
    "Non-spike"
)

# Load held-out model predictions
pred = pd.read_csv(PREDICTION_FILE)
pred["target_date"] = pd.to_datetime(pred["target_date"])

# Match each prediction with its actual target-day event
merged = pred.merge(
    df[["date", "moisture_change", "event_type"]],
    left_on="target_date",
    right_on="date",
    how="left"
)

if merged["event_type"].isna().any():
    raise ValueError("Some prediction dates could not be matched.")

def calculate_metrics(group):
    actual = group["actual_soil_moisture"]
    model = group["predicted_soil_moisture"]
    baseline = group["persistence_prediction"]

    return {
        "records": len(group),
        "model_MAE": mean_absolute_error(actual, model),
        "baseline_MAE": mean_absolute_error(actual, baseline),
        "model_RMSE": np.sqrt(mean_squared_error(actual, model)),
        "baseline_RMSE": np.sqrt(mean_squared_error(actual, baseline)),
        "model_bias": (model - actual).mean()
    }

print("\n" + "=" * 70)
print("SPIKE VS NON-SPIKE PERFORMANCE")
print("=" * 70)

results = {}

for event in ["Spike", "Non-spike"]:
    group = merged[merged["event_type"] == event]

    results[event] = calculate_metrics(group)

    print(f"\n{event.upper()} DAYS")
    print("Records:", results[event]["records"])
    print("Model MAE:", round(results[event]["model_MAE"], 6))
    print("Baseline MAE:", round(results[event]["baseline_MAE"], 6))
    print("Model RMSE:", round(results[event]["model_RMSE"], 6))
    print("Baseline RMSE:", round(results[event]["baseline_RMSE"], 6))
    print("Model bias:", round(results[event]["model_bias"], 6))

# Overall performance
print("\n" + "=" * 70)
print("OVERALL TEST PERFORMANCE")
print("=" * 70)

overall = calculate_metrics(merged)

for key, value in overall.items():
    print(f"{key}: {value:.6f}" if isinstance(value, (int, float)) else value)

# Find largest spike-day prediction errors
spike_predictions = merged[
    merged["event_type"] == "Spike"
].copy()

spike_predictions["absolute_error"] = (
    spike_predictions["actual_soil_moisture"]
    - spike_predictions["predicted_soil_moisture"]
).abs()

print("\n" + "=" * 70)
print("LARGEST SPIKE-DAY PREDICTION ERRORS")
print("=" * 70)

columns = [
    "target_date",
    "actual_soil_moisture",
    "predicted_soil_moisture",
    "persistence_prediction",
    "moisture_change",
    "absolute_error"
]

print(
    spike_predictions.nlargest(15, "absolute_error")[columns]
    .to_string(index=False)
)

# Save detailed results
merged.to_csv(OUTPUT_FILE, index=False)

print("\nResults saved to:")
print(OUTPUT_FILE)

print("\n" + "=" * 70)
print("SPIKE PERFORMANCE ANALYSIS COMPLETED")
print("=" * 70)
