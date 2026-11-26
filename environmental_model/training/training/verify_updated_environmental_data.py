
import pandas as pd
import numpy as np
from pathlib import Path

print("=" * 75)
print("CROPSENTRY - UPDATED ENVIRONMENTAL DATA VALIDATION")
print("=" * 75)

ROOT = Path(__file__).resolve().parents[3]

updated_file = (
    ROOT / "environmental_model" / "preprocessing"
    / "updated_combined_era5land_environmental_data.csv"
)

training_file = (
    ROOT / "environmental_model" / "preprocessing"
    / "era5land_soil_moisture_training_data.csv"
)

if not updated_file.exists():
    raise FileNotFoundError(f"Updated dataset not found: {updated_file}")

df = pd.read_csv(updated_file, parse_dates=["date"])
training = pd.read_csv(training_file)

soil_columns = [
    "soil_moisture_0_to_7cm (m³/m³)",
    "soil_moisture_7_to_28cm (m³/m³)",
    "soil_moisture_28_to_100cm (m³/m³)",
    "soil_moisture_100_to_255cm (m³/m³)"
]

weather_columns = [
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "WS2M",
    "PRECTOTCORR"
]

required_columns = ["date"] + soil_columns + weather_columns

print("\n1. DATASET OVERVIEW")
print("-" * 75)
print("Total records:", len(df))
print("Date range:", df["date"].min().date(), "to", df["date"].max().date())
print("Total columns:", len(df.columns))

print("\n2. COLUMN VALIDATION")
print("-" * 75)

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    print("FAILED - Missing columns:", missing_columns)
else:
    print("PASSED - All expected environmental columns exist.")

print("\n3. DATE VALIDATION")
print("-" * 75)

print("Duplicate dates:", df["date"].duplicated().sum())

df = df.sort_values("date").reset_index(drop=True)

date_gaps = df["date"].diff().dt.days
gap_count = (date_gaps > 1).sum()

print("Date gaps:", gap_count)

if gap_count:
    print("Gap details:")
    print(df.loc[date_gaps > 1, ["date"]])

print("\n4. MISSING VALUE VALIDATION")
print("-" * 75)

if missing_columns:
    print("Skipped because required columns are missing.")
else:
    missing_values = df[required_columns].isnull().sum()
    print(missing_values.to_string())
    print("Total missing values:", missing_values.sum())

print("\n5. NUMERIC AND RANGE VALIDATION")
print("-" * 75)

numeric_columns = soil_columns + weather_columns

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

print("Non-numeric or missing values:",
      df[numeric_columns].isna().sum().sum())

print("\nSoil moisture range:")
for col in soil_columns:
    print(
        f"{col}: "
        f"min={df[col].min():.5f}, "
        f"max={df[col].max():.5f}"
    )

print("\nWeather range:")
for col in weather_columns:
    print(
        f"{col}: "
        f"min={df[col].min():.3f}, "
        f"max={df[col].max():.3f}"
    )

invalid_soil = (
    (df[soil_columns] < 0) |
    (df[soil_columns] > 1)
).any().any()

negative_rainfall = (df["PRECTOTCORR"] < 0).any()

print("\nSoil moisture outside 0-1:", invalid_soil)
print("Negative rainfall:", negative_rainfall)

print("\n6. TRAINING SCHEMA COMPATIBILITY")
print("-" * 75)

print("Training dataset records:", len(training))

training_soil_columns = [
    col for col in soil_columns if col in training.columns
]

training_weather_columns = [
    col for col in weather_columns if col in training.columns
]

print("Soil columns shared with training:",
      len(training_soil_columns), "/", len(soil_columns))

print("Weather columns shared with training:",
      len(training_weather_columns), "/", len(weather_columns))

print("\n7. LATEST OBSERVATIONS")
print("-" * 75)

print(df.tail(5).to_string(index=False))

print("\n8. FINAL VALIDATION STATUS")
print("=" * 75)

checks = {
    "All required columns exist": not missing_columns,
    "No duplicate dates": df["date"].duplicated().sum() == 0,
    "No date gaps": gap_count == 0,
    "No missing numeric values": df[numeric_columns].isna().sum().sum() == 0,
    "Soil moisture within 0-1": not invalid_soil,
    "Rainfall is non-negative": not negative_rainfall
}

for name, passed in checks.items():
    print(f"{'PASSED' if passed else 'FAILED'} - {name}")

if all(checks.values()):
    print("\nALL VALIDATION CHECKS PASSED.")
else:
    print("\nVALIDATION NEEDS INVESTIGATION.")

print("=" * 75)
