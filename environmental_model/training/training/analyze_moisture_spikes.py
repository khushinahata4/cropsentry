
import pandas as pd
from pathlib import Path

print("=" * 70)
print("CROPSENTRY - SOIL MOISTURE SPIKE ANALYSIS")
print("=" * 70)

project_root = Path(__file__).resolve().parents[3]

data_path = (
    project_root
    / "environmental_model"
    / "preprocessing"
    / "combined_era5land_environmental_data.csv"
)

predictions_path = (
    project_root
    / "environmental_model"
    / "training"
    / "era5land_test_predictions.csv"
)

output_path = (
    project_root
    / "environmental_model"
    / "training"
    / "era5land_moisture_spike_analysis.csv"
)

# Load daily environmental data
df = pd.read_csv(data_path, parse_dates=["date"])

soil_column = "soil_moisture_0_to_7cm (m³/m³)"

# Calculate daily moisture change
df = df.sort_values("date").reset_index(drop=True)

df["previous_moisture"] = df[soil_column].shift(1)

df["moisture_change"] = (
    df[soil_column] - df["previous_moisture"]
)

# Load predictions
pred = pd.read_csv(
    predictions_path,
    parse_dates=["target_date"]
)

# Identify large-error events
pred["absolute_error"] = (
    pred["actual_soil_moisture"]
    - pred["predicted_soil_moisture"]
).abs()

worst_dates = pred.nlargest(10, "absolute_error")[
    ["target_date", "absolute_error"]
]

# Investigate seven-day windows
results = []

for _, event in worst_dates.iterrows():

    target = event["target_date"]

    start = target - pd.Timedelta(days=3)
    end = target + pd.Timedelta(days=3)

    window = df[
        (df["date"] >= start)
        & (df["date"] <= end)
    ].copy()

    window["worst_event_date"] = target
    window["event_error"] = event["absolute_error"]

    results.append(window)

analysis = pd.concat(results, ignore_index=True)

columns = [
    "worst_event_date",
    "date",
    soil_column,
    "previous_moisture",
    "moisture_change",
    "PRECTOTCORR",
    "T2M",
    "RH2M",
    "event_error"
]

analysis = analysis[columns]

print("\nMOISTURE SPIKE INVESTIGATION")
print("=" * 70)

for event_date in worst_dates["target_date"]:

    subset = analysis[
        analysis["worst_event_date"] == event_date
    ]

    print("\nEvent:", event_date.date())

    print(
        subset.drop(columns=["worst_event_date"])
        .round(5)
        .to_string(index=False)
    )

analysis.to_csv(output_path, index=False)

print("\nAnalysis saved successfully:")
print(output_path)

print("\n" + "=" * 70)
print("MOISTURE SPIKE ANALYSIS COMPLETED")
print("=" * 70)
