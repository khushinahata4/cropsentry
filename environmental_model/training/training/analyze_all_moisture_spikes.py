
import pandas as pd
import numpy as np
from pathlib import Path

print("=" * 70)
print("CROPSENTRY - COMPLETE SOIL MOISTURE SPIKE ANALYSIS")
print("=" * 70)

# Project paths
ROOT = Path(__file__).resolve().parents[3]

DATA_FILE = (
    ROOT
    / "environmental_model"
    / "preprocessing"
    / "combined_era5land_environmental_data.csv"
)

OUTPUT_DIR = ROOT / "environmental_model" / "training"

OUTPUT_FILE = OUTPUT_DIR / "era5land_all_moisture_spikes.csv"

# Load dataset
print("\nLoading environmental dataset...")

df = pd.read_csv(DATA_FILE)
df["date"] = pd.to_datetime(df["date"])

moisture_col = "soil_moisture_0_to_7cm (m³/m³)"

df = df.sort_values("date").reset_index(drop=True)

# Calculate daily moisture changes
df["previous_moisture"] = df[moisture_col].shift(1)

df["moisture_change"] = (
    df[moisture_col] - df["previous_moisture"]
)

# Identify significant increases
# Threshold: increase of at least 0.05 m³/m³ in one day
SPIKE_THRESHOLD = 0.05

spikes = df[
    df["moisture_change"] >= SPIKE_THRESHOLD
].copy()

# Add year and rainfall categories
spikes["year"] = spikes["date"].dt.year

spikes["rainfall_category"] = np.select(
    [
        spikes["PRECTOTCORR"] < 1,
        spikes["PRECTOTCORR"] < 5,
        spikes["PRECTOTCORR"] < 10
    ],
    [
        "Very low rainfall",
        "Low rainfall",
        "Moderate rainfall"
    ],
    default="High rainfall"
)

# Display overall results
print("\n" + "=" * 70)
print("OVERALL SPIKE STATISTICS")
print("=" * 70)

print("Total dataset records:", len(df))
print("Significant moisture spikes:", len(spikes))

if len(spikes) > 0:
    print(
        "Average moisture increase:",
        round(spikes["moisture_change"].mean(), 5)
    )

    print(
        "Average rainfall on spike days:",
        round(spikes["PRECTOTCORR"].mean(), 3),
        "mm"
    )

    print(
        "Median rainfall on spike days:",
        round(spikes["PRECTOTCORR"].median(), 3),
        "mm"
    )

# Year-wise statistics
print("\n" + "=" * 70)
print("YEAR-WISE MOISTURE SPIKE STATISTICS")
print("=" * 70)

yearly = spikes.groupby("year").agg(
    spike_count=("moisture_change", "count"),
    average_moisture_increase=("moisture_change", "mean"),
    average_rainfall=("PRECTOTCORR", "mean"),
    median_rainfall=("PRECTOTCORR", "median")
).round(5)

print(yearly.to_string())

# Rainfall category statistics
print("\n" + "=" * 70)
print("RAINFALL CATEGORY ANALYSIS")
print("=" * 70)

rainfall_summary = spikes.groupby(
    "rainfall_category",
    observed=True
).agg(
    spike_count=("moisture_change", "count"),
    average_moisture_increase=("moisture_change", "mean"),
    average_rainfall=("PRECTOTCORR", "mean")
).round(5)

print(rainfall_summary.to_string())

# Display largest spikes
print("\n" + "=" * 70)
print("TOP 20 LARGEST MOISTURE INCREASES")
print("=" * 70)

columns = [
    "date",
    "previous_moisture",
    moisture_col,
    "moisture_change",
    "PRECTOTCORR",
    "T2M",
    "RH2M"
]

print(
    spikes.nlargest(20, "moisture_change")[columns]
    .to_string(index=False)
)

# Save results
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

spikes.to_csv(OUTPUT_FILE, index=False)

print("\nResults saved successfully:")
print(OUTPUT_FILE)

print("\n" + "=" * 70)
print("MOISTURE SPIKE ANALYSIS COMPLETED")
print("=" * 70)
