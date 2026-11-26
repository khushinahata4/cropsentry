
import os
import numpy as np
import pandas as pd

print("=" * 65)
print("CROPSENTRY - ERA5-LAND TRAINING DATA PREPARATION")
print("=" * 65)

# Input and output paths
input_path = (
    "environmental_model/preprocessing/"
    "combined_era5land_environmental_data.csv"
)

output_path = (
    "environmental_model/preprocessing/"
    "era5land_soil_moisture_training_data.csv"
)

# Load combined dataset
print("\nLoading combined ERA5-Land dataset...")

df = pd.read_csv(input_path, parse_dates=["date"])

print("Records loaded:", len(df))

# Define soil moisture features
soil_columns = [
    "soil_moisture_0_to_7cm (m³/m³)",
    "soil_moisture_7_to_28cm (m³/m³)",
    "soil_moisture_28_to_100cm (m³/m³)",
    "soil_moisture_100_to_255cm (m³/m³)"
]

# Define weather features
weather_columns = [
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "WS2M",
    "PRECTOTCORR"
]

# Check required columns
required_columns = ["date"] + soil_columns + weather_columns

for column in required_columns:
    if column not in df.columns:
        raise ValueError(f"Missing required column: {column}")

# Sort chronologically
df = df.sort_values("date").reset_index(drop=True)

# Create seasonal features
print("\nCreating seasonal features...")

day_of_year = df["date"].dt.day_of_year

df["day_of_year_sin"] = np.sin(
    2 * np.pi * day_of_year / 365.25
)

df["day_of_year_cos"] = np.cos(
    2 * np.pi * day_of_year / 365.25
)

# Create next-day target
print("\nCreating next-day soil moisture target...")

target_column = "soil_moisture_0_to_7cm (m³/m³)"

df["target_next_day"] = df[target_column].shift(-1)

df["target_date"] = df["date"].shift(-1)

# Select features
feature_columns = (
    soil_columns
    + weather_columns
    + ["day_of_year_sin", "day_of_year_cos"]
)

training_data = df[
    ["date"] + feature_columns
    + ["target_date", "target_next_day"]
].copy()

# Remove final row because next-day target is unavailable
training_data = training_data.dropna().reset_index(drop=True)

# Verify target dates
expected_target_dates = (
    training_data["date"] + pd.Timedelta(days=1)
)

target_dates_correct = (
    training_data["target_date"] == expected_target_dates
).all()

# Verify data
print("\n" + "=" * 65)
print("TRAINING DATA VERIFICATION")
print("=" * 65)

print("Total records:", len(training_data))
print("Input features:", len(feature_columns))

print("\nFeature columns:")
for column in feature_columns:
    print("-", column)

print("\nTarget: Next-day surface soil moisture")

print("\nDate range:")
print("Start:", training_data["date"].min())
print("End:", training_data["date"].max())

print("\nTarget date validation:", target_dates_correct)

print("\nMissing values:")
print(training_data.isnull().sum().to_string())

print("\nFirst five records:")
print(training_data.head().to_string(index=False))

# Save training dataset
os.makedirs(os.path.dirname(output_path), exist_ok=True)

training_data.to_csv(output_path, index=False)

print("\n" + "=" * 65)
print("ERA5-LAND TRAINING DATA CREATED SUCCESSFULLY!")
print("=" * 65)

print("Saved:", output_path)
