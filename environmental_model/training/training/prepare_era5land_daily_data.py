
import os
import pandas as pd

print("=" * 60)
print("CROPSENTRY - ERA5-LAND DAILY DATA PREPARATION")
print("=" * 60)

input_path = (
    "datasets/environmental/"
    "open-meteo-13.00N77.60E927m.csv"
)

output_path = (
    "datasets/environmental/"
    "era5land_daily_soil_moisture.csv"
)

print("\nLoading ERA5-Land hourly dataset...")

df = pd.read_csv(input_path, skiprows=2)

df["time"] = pd.to_datetime(df["time"])

print("Hourly records:", len(df))

# Convert UTC to NASA POWER Local Solar Time.
# The relevant POWER longitude band is centred at 75°E.
df["time"] = df["time"] + pd.Timedelta(hours=5)

soil_columns = [
    "soil_moisture_0_to_7cm (m³/m³)",
    "soil_moisture_7_to_28cm (m³/m³)",
    "soil_moisture_28_to_100cm (m³/m³)",
    "soil_moisture_100_to_255cm (m³/m³)"
]

print("\nAggregating hourly values into daily means...")

daily = (
    df.set_index("time")[soil_columns]
    .resample("D")
    .mean()
)

# Remove incomplete boundary days
daily = daily.iloc[1:-1].copy()

daily.index.name = "date"

daily = daily.reset_index()

print("\nChecking prepared dataset...")

print("Daily records:", len(daily))
print("Start date:", daily["date"].min())
print("End date:", daily["date"].max())

print("\nMissing values:")
print(daily.isnull().sum().to_string())

print("\nSoil moisture statistics:")
print(daily[soil_columns].describe().round(4).to_string())

os.makedirs(os.path.dirname(output_path), exist_ok=True)

daily.to_csv(output_path, index=False)

print("\nSaved successfully:")
print(output_path)

print("\nERA5-LAND DAILY PREPARATION COMPLETED!")
print("=" * 60)
