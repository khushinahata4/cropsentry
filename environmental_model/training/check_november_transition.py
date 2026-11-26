
import pandas as pd

file_path = (
    "datasets/environmental/"
    "open-meteo-12.97N77.56E927m.csv"
)

print("Loading original hourly dataset...")

df = pd.read_csv(file_path, skiprows=2)
df["time"] = pd.to_datetime(df["time"])

soil_columns = [
    "soil_moisture_0_to_7cm (m³/m³)",
    "soil_moisture_7_to_28cm (m³/m³)",
    "soil_moisture_28_to_100cm (m³/m³)",
    "soil_moisture_100_to_255cm (m³/m³)"
]

# Inspect original UTC timestamps without shifting them
start = "2024-11-10"
end = "2024-11-16"

sample = df[
    (df["time"] >= start) &
    (df["time"] < end)
].copy()

print("\nHOURLY SOIL MOISTURE STATISTICS BY UTC DATE")

summary = sample.groupby(
    sample["time"].dt.date
)[soil_columns].agg(["mean", "min", "max", "std", "count"])

print(summary.round(5).to_string())

print("\nFIRST 12 HOURLY RECORDS ON NOVEMBER 12")
print(
    sample[sample["time"].dt.date == pd.Timestamp("2024-11-12").date()]
    .head(12)
    .to_string(index=False)
)

print("\nFIRST 12 HOURLY RECORDS ON NOVEMBER 13")
print(
    sample[sample["time"].dt.date == pd.Timestamp("2024-11-13").date()]
    .head(12)
    .to_string(index=False)
)

print("\nCHECK COMPLETED!")
