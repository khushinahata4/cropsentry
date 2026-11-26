
import pandas as pd

file_path = (
    "datasets/environmental/"
    "open-meteo-12.97N77.56E927m.csv"
)

print("Loading original hourly Open-Meteo dataset...")

df = pd.read_csv(file_path, skiprows=2)

df["time"] = pd.to_datetime(df["time"])

soil_columns = [
    "soil_moisture_0_to_7cm (m³/m³)",
    "soil_moisture_7_to_28cm (m³/m³)",
    "soil_moisture_28_to_100cm (m³/m³)",
    "soil_moisture_100_to_255cm (m³/m³)"
]

# Select the same period
sample = df[
    (df["time"] >= "2024-12-20") &
    (df["time"] <= "2025-01-15 23:00:00")
].copy()

print("\nORIGINAL HOURLY SOIL MOISTURE DATA")
print(sample[["time"] + soil_columns].head(20).to_string(index=False))

print("\nHOURLY STATISTICS FOR EACH SOIL DEPTH")
print(sample[soil_columns].describe().round(6).to_string())

print("\nNUMBER OF UNIQUE VALUES")
print(sample[soil_columns].nunique().to_string())

print("\nCHECK COMPLETED!")
