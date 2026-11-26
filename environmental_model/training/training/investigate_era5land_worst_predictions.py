
import pandas as pd
from pathlib import Path

print("=" * 75)
print("CROPSENTRY - INVESTIGATION OF LARGEST PREDICTION ERRORS")
print("=" * 75)

# Project paths
project_root = Path(__file__).resolve().parents[3]

predictions_path = (
    project_root / "environmental_model"
    / "training" / "era5land_test_predictions.csv"
)

training_path = (
    project_root / "environmental_model"
    / "preprocessing"
    / "era5land_soil_moisture_training_data.csv"
)

output_path = (
    project_root / "environmental_model"
    / "training"
    / "era5land_worst_prediction_investigation.csv"
)

# Load files
print("\nLoading datasets...")

pred = pd.read_csv(
    predictions_path,
    parse_dates=["date", "target_date"]
)

data = pd.read_csv(
    training_path,
    parse_dates=["date", "target_date"]
)

# Calculate absolute errors
pred["absolute_error"] = (
    pred["predicted_soil_moisture"]
    - pred["actual_soil_moisture"]
).abs()

# Find the 10 worst prediction dates
worst = (
    pred.nlargest(10, "absolute_error")
    .sort_values("target_date")
)

print("\n10 largest error dates:")
print(
    worst[
        ["target_date", "actual_soil_moisture",
         "predicted_soil_moisture", "absolute_error"]
    ].to_string(index=False)
)

# Merge predictions with their input features
merged = pred.merge(
    data,
    on=["date", "target_date"],
    how="left",
    suffixes=("_prediction", "_input"),
    validate="one_to_one"
)

# Features to inspect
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

feature_columns = [
    col for col in soil_columns + weather_columns
    if col in merged.columns
]

# Inspect three days before and after each worst date
all_windows = []

print("\n" + "=" * 75)
print("NEIGHBOURING-DAY INVESTIGATION")
print("=" * 75)

for _, worst_row in worst.iterrows():

    target = worst_row["target_date"]

    start = target - pd.Timedelta(days=3)
    end = target + pd.Timedelta(days=3)

    window = merged[
        (merged["target_date"] >= start)
        & (merged["target_date"] <= end)
    ].copy()

    window["worst_event_date"] = target

    all_windows.append(window)

    print("\n" + "-" * 75)
    print("WORST EVENT:", target.date())
    print(
        "Absolute error:",
        round(worst_row["absolute_error"], 6)
    )

    display_columns = [
        "target_date",
        "actual_soil_moisture",
        "predicted_soil_moisture",
        "persistence_prediction",
        "absolute_error"
    ] + feature_columns

    print(
        window[display_columns]
        .round(5)
        .to_string(index=False)
    )

# Combine all investigation windows
investigation = pd.concat(
    all_windows,
    ignore_index=True
)

investigation = investigation.drop_duplicates(
    subset=["target_date", "worst_event_date"]
)

investigation.to_csv(output_path, index=False)

print("\n" + "=" * 75)
print("INVESTIGATION COMPLETED")
print("=" * 75)

print("Investigation records:", len(investigation))
print("Output file:")
print(output_path)
