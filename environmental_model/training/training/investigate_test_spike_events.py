
import pandas as pd
import numpy as np
from pathlib import Path

print("=" * 75)
print("CROPSENTRY - TEST SET SPIKE EVENT INVESTIGATION")
print("=" * 75)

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
    / "era5land_test_spike_event_investigation.csv"
)

print("\nLoading environmental dataset...")

df = pd.read_csv(DATA_FILE)
df["date"] = pd.to_datetime(df["date"])
df = df.sort_values("date").reset_index(drop=True)

surface = "soil_moisture_0_to_7cm (m³/m³)"
middle = "soil_moisture_7_to_28cm (m³/m³)"
deep1 = "soil_moisture_28_to_100cm (m³/m³)"
deep2 = "soil_moisture_100_to_255cm (m³/m³)"

# Previous-day conditions
df["previous_surface_moisture"] = df[surface].shift(1)
df["previous_middle_moisture"] = df[middle].shift(1)
df["previous_deep1_moisture"] = df[deep1].shift(1)
df["previous_deep2_moisture"] = df[deep2].shift(1)

df["previous_day_rainfall"] = df["PRECTOTCORR"].shift(1)
df["rainfall_two_days_before"] = df["PRECTOTCORR"].shift(2)

# Rename environmental date before merging
df = df.rename(columns={"date": "environment_date"})

print("Loading model predictions...")

pred = pd.read_csv(PREDICTION_FILE)
pred["target_date"] = pd.to_datetime(pred["target_date"])

# Merge using explicitly named date columns
merged = pred.merge(
    df,
    left_on="target_date",
    right_on="environment_date",
    how="left",
    validate="one_to_one"
)

if merged["environment_date"].isna().any():
    raise ValueError("Some prediction dates could not be matched.")

# Identify actual target-day spikes
merged["actual_moisture_change"] = (
    merged[surface] - merged["previous_surface_moisture"]
)

merged["is_spike"] = (
    merged["actual_moisture_change"] >= 0.05
)

spikes = merged[merged["is_spike"]].copy()

print("\n" + "=" * 75)
print("TEST SET SUMMARY")
print("=" * 75)

print("Total test predictions:", len(merged))
print("Spike events:", len(spikes))

# Calculate prediction errors
spikes["prediction_error"] = (
    spikes["predicted_soil_moisture"]
    - spikes["actual_soil_moisture"]
)

spikes["absolute_error"] = (
    spikes["prediction_error"].abs()
)

columns = [
    "target_date",
    "previous_surface_moisture",
    "previous_middle_moisture",
    "previous_day_rainfall",
    "rainfall_two_days_before",
    "T2M",
    "RH2M",
    "PRECTOTCORR",
    "actual_moisture_change",
    "actual_soil_moisture",
    "predicted_soil_moisture",
    "prediction_error",
    "absolute_error"
]

print("\n" + "=" * 75)
print("ALL TEST SPIKE EVENTS")
print("=" * 75)

print(
    spikes[columns]
    .sort_values("target_date")
    .round(5)
    .to_string(index=False)
)

# Compare previous-day conditions
normal = merged[~merged["is_spike"]].copy()

comparison_columns = [
    "previous_surface_moisture",
    "previous_middle_moisture",
    "previous_day_rainfall",
    "rainfall_two_days_before",
    "T2M",
    "RH2M"
]

print("\n" + "=" * 75)
print("PREVIOUS-DAY CONDITIONS: SPIKE VS NON-SPIKE")
print("=" * 75)

comparison = pd.DataFrame({
    "Spike_days": spikes[comparison_columns].mean(),
    "Non_spike_days": normal[comparison_columns].mean()
})

comparison["Difference"] = (
    comparison["Spike_days"]
    - comparison["Non_spike_days"]
)

print(comparison.round(5).to_string())

# Target-day rainfall: diagnostic only
print("\n" + "=" * 75)
print("TARGET-DAY RAINFALL - DIAGNOSTIC ONLY")
print("=" * 75)

print(
    "Spike-day average rainfall:",
    round(spikes["PRECTOTCORR"].mean(), 3),
    "mm"
)

print(
    "Non-spike-day average rainfall:",
    round(normal["PRECTOTCORR"].mean(), 3),
    "mm"
)

print(
    "\nTarget-day rainfall must not be used as a previous-day "
    "forecast input."
)

# Save investigation
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

spikes[columns].sort_values(
    "target_date"
).to_csv(OUTPUT_FILE, index=False)

print("\nInvestigation saved to:")
print(OUTPUT_FILE)

print("\n" + "=" * 75)
print("TEST SPIKE EVENT INVESTIGATION COMPLETED")
print("=" * 75)
