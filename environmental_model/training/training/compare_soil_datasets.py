
import os
import numpy as np
import pandas as pd

print("=" * 65)
print("CROPSENTRY - ORIGINAL VS ERA5-LAND COMPARISON")
print("=" * 65)

# Dataset paths
original_path = (
    "datasets/environmental/"
    "open-meteo-12.97N77.56E927m.csv"
)

era5_path = (
    "datasets/environmental/"
    "open-meteo-13.00N77.60E927m.csv"
)

# Load datasets
print("\nLoading original dataset...")
original = pd.read_csv(original_path, skiprows=2)

print("Loading ERA5-Land dataset...")
era5 = pd.read_csv(era5_path, skiprows=2)

# Parse timestamps
original["time"] = pd.to_datetime(original["time"])
era5["time"] = pd.to_datetime(era5["time"])

# Soil moisture columns
soil_columns = [
    "soil_moisture_0_to_7cm (m³/m³)",
    "soil_moisture_7_to_28cm (m³/m³)",
    "soil_moisture_28_to_100cm (m³/m³)",
    "soil_moisture_100_to_255cm (m³/m³)"
]

# Check columns
for column in soil_columns:
    if column not in original.columns:
        raise ValueError(f"Missing from original dataset: {column}")

    if column not in era5.columns:
        raise ValueError(f"Missing from ERA5-Land dataset: {column}")

# Keep required columns and rename
original = original[["time"] + soil_columns].copy()
era5 = era5[["time"] + soil_columns].copy()

original = original.rename(
    columns={col: col + "_original" for col in soil_columns}
)

era5 = era5.rename(
    columns={col: col + "_era5land" for col in soil_columns}
)

# Match common timestamps
print("\nMatching timestamps...")

merged = pd.merge(
    original,
    era5,
    on="time",
    how="inner",
    validate="one_to_one"
)

print("Original records:", len(original))
print("ERA5-Land records:", len(era5))
print("Common timestamps:", len(merged))

if merged.empty:
    raise ValueError("No common timestamps found!")

# Compare hourly soil moisture
print("\n" + "=" * 65)
print("HOURLY SOIL MOISTURE COMPARISON")
print("=" * 65)

results = []

for column in soil_columns:

    old_col = column + "_original"
    new_col = column + "_era5land"

    difference = merged[new_col] - merged[old_col]

    mae = difference.abs().mean()
    rmse = np.sqrt((difference ** 2).mean())
    correlation = merged[old_col].corr(merged[new_col])

    results.append({
        "soil_layer": column,
        "original_mean": merged[old_col].mean(),
        "era5land_mean": merged[new_col].mean(),
        "MAE": mae,
        "RMSE": rmse,
        "correlation": correlation
    })

    print("\n", column)
    print("Original mean:", round(merged[old_col].mean(), 5))
    print("ERA5-Land mean:", round(merged[new_col].mean(), 5))
    print("MAE:", round(mae, 5))
    print("RMSE:", round(rmse, 5))
    print("Correlation:", round(correlation, 5))

# Save hourly comparison
output_folder = "environmental_model/training"

os.makedirs(output_folder, exist_ok=True)

hourly_path = os.path.join(
    output_folder,
    "hourly_soil_dataset_comparison.csv"
)

merged.to_csv(hourly_path, index=False)

# Daily aggregation using the same UTC date boundaries
print("\n" + "=" * 65)
print("CREATING DAILY COMPARISON")
print("=" * 65)

original_daily = (
    original.set_index("time")
    .resample("D")
    .mean()
)

era5_daily = (
    era5.set_index("time")
    .resample("D")
    .mean()
)

daily = pd.merge(
    original_daily,
    era5_daily,
    left_index=True,
    right_index=True,
    how="inner",
    validate="one_to_one"
)

daily.index.name = "date"

daily_path = os.path.join(
    output_folder,
    "daily_soil_dataset_comparison.csv"
)

daily.to_csv(daily_path)

print("Daily records compared:", len(daily))

# Monthly comparison
print("\n" + "=" * 65)
print("MONTHLY COMPARISON: NOVEMBER 2024")
print("=" * 65)

november = daily.loc["2024-11-01":"2024-11-30"]

for column in soil_columns:

    old_col = column + "_original"
    new_col = column + "_era5land"

    print("\n", column)
    print(
        "Original November mean:",
        round(november[old_col].mean(), 5)
    )
    print(
        "ERA5-Land November mean:",
        round(november[new_col].mean(), 5)
    )

# Annual comparison
print("\n" + "=" * 65)
print("ANNUAL COMPARISON")
print("=" * 65)

daily["year"] = daily.index.year

for column in soil_columns:

    old_col = column + "_original"
    new_col = column + "_era5land"

    print("\n", column)

    annual = daily.groupby("year")[
        [old_col, new_col]
    ].mean()

    print(annual.round(5).to_string())

# Save summary
summary_path = os.path.join(
    output_folder,
    "soil_dataset_comparison_summary.csv"
)

pd.DataFrame(results).to_csv(summary_path, index=False)

print("\n" + "=" * 65)
print("COMPARISON COMPLETED")
print("=" * 65)

print("Saved files:")
print(hourly_path)
print(daily_path)
print(summary_path)
