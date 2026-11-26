
import pandas as pd
from pathlib import Path

print("=" * 70)
print("CROPSENTRY - RAINFALL LAG RELATIONSHIP ANALYSIS")
print("=" * 70)

ROOT = Path(__file__).resolve().parents[3]

DATA_FILE = (
    ROOT
    / "environmental_model"
    / "preprocessing"
    / "combined_era5land_environmental_data.csv"
)

OUTPUT_DIR = ROOT / "environmental_model" / "training"

df = pd.read_csv(DATA_FILE)
df["date"] = pd.to_datetime(df["date"])
df = df.sort_values("date").reset_index(drop=True)

moisture_col = "soil_moisture_0_to_7cm (m³/m³)"

# Calculate daily surface moisture change
df["moisture_change"] = df[moisture_col].diff()

# Define significant moisture spikes
SPIKE_THRESHOLD = 0.05

df["is_spike"] = (
    df["moisture_change"] >= SPIKE_THRESHOLD
)

# Rainfall before the event day
df["rainfall_previous_day"] = (
    df["PRECTOTCORR"].shift(1)
)

df["rainfall_two_days_before"] = (
    df["PRECTOTCORR"].shift(2)
)

df["rainfall_three_days_before"] = (
    df["PRECTOTCORR"].shift(3)
)

df["rainfall_previous_2_days"] = (
    df["rainfall_previous_day"]
    + df["rainfall_two_days_before"]
)

df["rainfall_previous_3_days"] = (
    df["rainfall_previous_2_days"]
    + df["rainfall_three_days_before"]
)

# Exclude initial rows with incomplete lagged rainfall
analysis = df.dropna(
    subset=[
        "moisture_change",
        "rainfall_previous_day",
        "rainfall_two_days_before",
        "rainfall_three_days_before"
    ]
).copy()

spike_days = analysis[
    analysis["is_spike"]
]

normal_days = analysis[
    ~analysis["is_spike"]
]

print("\nTOTAL RECORDS:", len(analysis))
print("SPIKE DAYS:", len(spike_days))
print("NON-SPIKE DAYS:", len(normal_days))

# Compare rainfall before spike and non-spike days
rainfall_columns = [
    "PRECTOTCORR",
    "rainfall_previous_day",
    "rainfall_two_days_before",
    "rainfall_three_days_before",
    "rainfall_previous_2_days",
    "rainfall_previous_3_days"
]

print("\n" + "=" * 70)
print("AVERAGE RAINFALL COMPARISON")
print("=" * 70)

comparison = pd.DataFrame({
    "Spike_days": spike_days[rainfall_columns].mean(),
    "Non_spike_days": normal_days[rainfall_columns].mean()
})

comparison["Difference"] = (
    comparison["Spike_days"]
    - comparison["Non_spike_days"]
)

print(comparison.round(3).to_string())

# Correlation between previous rainfall and moisture change
print("\n" + "=" * 70)
print("CORRELATION WITH MOISTURE CHANGE")
print("=" * 70)

for column in rainfall_columns:
    correlation = analysis[
        [column, "moisture_change"]
    ].corr().iloc[0, 1]

    print(
        f"{column}: {correlation:.5f}"
    )

# Count spike events following different rainfall amounts
print("\n" + "=" * 70)
print("SPIKE EVENTS BY PREVIOUS 2-DAY RAINFALL")
print("=" * 70)

spike_rainfall = spike_days.copy()

spike_rainfall["rainfall_group"] = pd.cut(
    spike_rainfall["rainfall_previous_2_days"],
    bins=[-0.01, 1, 5, 10, 20, float("inf")],
    labels=[
        "0-1 mm",
        "1-5 mm",
        "5-10 mm",
        "10-20 mm",
        "Above 20 mm"
    ]
)

print(
    spike_rainfall["rainfall_group"]
    .value_counts(sort=False)
    .to_string()
)

# Save detailed results
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

detail_file = (
    OUTPUT_DIR
    / "era5land_rainfall_lag_analysis.csv"
)

summary_file = (
    OUTPUT_DIR
    / "era5land_rainfall_lag_comparison.csv"
)

analysis.to_csv(detail_file, index=False)
comparison.to_csv(summary_file)

print("\nDetailed analysis saved to:")
print(detail_file)

print("\nRainfall comparison saved to:")
print(summary_file)

print("\n" + "=" * 70)
print("RAINFALL LAG ANALYSIS COMPLETED")
print("=" * 70)
