
import os
import pandas as pd

print("=" * 65)
print("CROPSENTRY - COMBINING ERA5-LAND AND NASA POWER DATA")
print("=" * 65)

# File paths
soil_path = (
    "datasets/environmental/"
    "era5land_daily_soil_moisture.csv"
)

power_path = (
    "datasets/environmental/"
    "POWER_Point_Daily_20150101_20251231_012d97N_077d58E_LST.csv"
)

output_path = (
    "environmental_model/preprocessing/"
    "combined_era5land_environmental_data.csv"
)

# STEP 1: Load ERA5-Land daily soil moisture
print("\nLoading ERA5-Land daily soil moisture...")

soil = pd.read_csv(soil_path, parse_dates=["date"])

print("Soil records:", len(soil))

# STEP 2: Find NASA POWER header row
print("\nReading NASA POWER dataset...")

with open(power_path, "r", encoding="utf-8-sig") as file:
    lines = file.readlines()

header_index = None

for i, line in enumerate(lines):
    columns = [item.strip().upper() for item in line.split(",")]

    if "YEAR" in columns and "DOY" in columns:
        header_index = i
        break

if header_index is None:
    raise ValueError("Could not find YEAR and DOY in NASA POWER CSV.")

# Load NASA POWER data
weather = pd.read_csv(power_path, skiprows=header_index)

weather.columns = weather.columns.str.strip()

print("Weather records:", len(weather))
print("Weather columns:", weather.columns.tolist())

# STEP 3: Create date column
if "YEAR" not in weather.columns or "DOY" not in weather.columns:
    raise ValueError("NASA POWER YEAR or DOY column is missing.")

weather["date"] = pd.to_datetime(
    weather["YEAR"].astype(int).astype(str)
    + weather["DOY"].astype(int).astype(str).str.zfill(3),
    format="%Y%j",
    errors="coerce"
)

if weather["date"].isna().any():
    raise ValueError("Invalid dates found in NASA POWER dataset.")

# STEP 4: Select required weather features
weather_columns = [
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "WS2M",
    "PRECTOTCORR"
]

for column in weather_columns:
    if column not in weather.columns:
        raise ValueError(f"Missing NASA POWER column: {column}")

weather = weather[["date"] + weather_columns].copy()

# STEP 5: Check duplicate dates
if soil["date"].duplicated().any():
    raise ValueError("Duplicate dates found in soil dataset.")

if weather["date"].duplicated().any():
    raise ValueError("Duplicate dates found in weather dataset.")

# STEP 6: Merge both datasets
print("\nCombining soil moisture and weather data...")

combined = pd.merge(
    soil,
    weather,
    on="date",
    how="inner",
    validate="one_to_one"
)

combined = combined.sort_values("date").reset_index(drop=True)

# STEP 7: Display dataset information
print("\n" + "=" * 65)
print("COMBINED DATASET SUMMARY")
print("=" * 65)

print("Total records:", len(combined))
print("Total columns:", len(combined.columns))
print("Start date:", combined["date"].min())
print("End date:", combined["date"].max())

print("\nColumn names:")
print(combined.columns.tolist())

print("\nMissing values:")
print(combined.isnull().sum().to_string())

print("\nFirst five records:")
print(combined.head().to_string(index=False))

# STEP 8: Save combined dataset
os.makedirs(os.path.dirname(output_path), exist_ok=True)

combined.to_csv(output_path, index=False)

print("\n" + "=" * 65)
print("COMBINATION COMPLETED SUCCESSFULLY!")
print("=" * 65)

print("Saved file:", output_path)
