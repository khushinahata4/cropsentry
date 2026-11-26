
import pandas as pd

file_path = (
    "datasets/environmental/"
    "open-meteo-12.97N77.56E927m.csv"
)

print("Loading original hourly dataset...")

df = pd.read_csv(file_path, skiprows=2)

df["time"] = pd.to_datetime(df["time"])

surface = "soil_moisture_0_to_7cm (m³/m³)"

df["year"] = df["time"].dt.year
df["month"] = df["time"].dt.month

df = df[df["year"].isin([2023, 2024, 2025])]

monthly = df.groupby(["year", "month"])[surface].agg(
    mean="mean",
    median="median",
    std="std",
    minimum="min",
    maximum="max"
)

print("\nMONTHLY SURFACE SOIL MOISTURE DISTRIBUTION")

print(monthly.round(4).to_string())

print("\nANALYSIS COMPLETED!")
