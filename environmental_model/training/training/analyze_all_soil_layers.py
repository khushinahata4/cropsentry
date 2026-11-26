
import pandas as pd
from pathlib import Path

print("=" * 70)
print("CROPSENTRY - FOUR-LAYER SOIL MOISTURE INVESTIGATION")
print("=" * 70)

ROOT = Path(__file__).resolve().parents[3]

DATA_FILE = (
    ROOT
    / "environmental_model"
    / "preprocessing"
    / "combined_era5land_environmental_data.csv"
)

OUTPUT_FILE = (
    ROOT
    / "environmental_model"
    / "training"
    / "era5land_four_layer_spike_analysis.csv"
)

df = pd.read_csv(DATA_FILE)
df["date"] = pd.to_datetime(df["date"])
df = df.sort_values("date").reset_index(drop=True)

soil_columns = [
    "soil_moisture_0_to_7cm (m³/m³)",
    "soil_moisture_7_to_28cm (m³/m³)",
    "soil_moisture_28_to_100cm (m³/m³)",
    "soil_moisture_100_to_255cm (m³/m³)"
]

# Calculate daily changes in all four layers
for col in soil_columns:
    df[col + "_change"] = df[col].diff()

# Calculate rainfall over current and preceding days
for days in [1, 2, 3]:
    df[f"rainfall_{days}day_total"] = (
        df["PRECTOTCORR"]
        .rolling(days)
        .sum()
    )

# Identify surface-layer spikes
surface_change = soil_columns[0] + "_change"

spikes = df[
    df[surface_change] >= 0.05
].copy()

# Check whether deeper layers also increased
change_columns = [
    col + "_change" for col in soil_columns
]

spikes["layers_increased"] = (
    spikes[change_columns] > 0
).sum(axis=1)

spikes["layers_with_large_increase"] = (
    spikes[change_columns] >= 0.05
).sum(axis=1)

# Display summary
print("\nTOTAL SURFACE SPIKES:", len(spikes))

print("\n" + "=" * 70)
print("HOW MANY SOIL LAYERS INCREASED?")
print("=" * 70)

print(
    spikes["layers_increased"]
    .value_counts()
    .sort_index()
    .to_string()
)

print("\n" + "=" * 70)
print("HOW MANY LAYERS HAD INCREASES OF AT LEAST 0.05?")
print("=" * 70)

print(
    spikes["layers_with_large_increase"]
    .value_counts()
    .sort_index()
    .to_string()
)

# Average change across all layers
print("\n" + "=" * 70)
print("AVERAGE MOISTURE CHANGE DURING SURFACE SPIKES")
print("=" * 70)

print(
    spikes[change_columns]
    .mean()
    .round(5)
    .to_string()
)

# Rainfall comparison
print("\n" + "=" * 70)
print("RAINFALL DURING SPIKE EVENTS")
print("=" * 70)

rain_columns = [
    "PRECTOTCORR",
    "rainfall_2day_total",
    "rainfall_3day_total"
]

print(
    spikes[rain_columns]
    .describe()
    .round(3)
    .to_string()
)

# Display largest surface spikes
print("\n" + "=" * 70)
print("TOP 15 EVENTS - ALL FOUR SOIL LAYERS")
print("=" * 70)

display_columns = (
    ["date"]
    + change_columns
    + rain_columns
    + ["layers_increased"]
)

print(
    spikes.nlargest(15, surface_change)[display_columns]
    .to_string(index=False)
)

# Save results
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
spikes.to_csv(OUTPUT_FILE, index=False)

print("\nAnalysis saved to:")
print(OUTPUT_FILE)

print("\n" + "=" * 70)
print("FOUR-LAYER INVESTIGATION COMPLETED")
print("=" * 70)
