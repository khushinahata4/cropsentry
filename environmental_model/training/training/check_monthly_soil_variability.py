
import pandas as pd

file_path = (
    "datasets/environmental/"
    "open-meteo-12.97N77.56E927m.csv"
)

df = pd.read_csv(file_path, skiprows=2)
df["time"] = pd.to_datetime(df["time"])

soil_columns = [
    "soil_moisture_0_to_7cm (m³/m³)",
    "soil_moisture_7_to_28cm (m³/m³)",
    "soil_moisture_28_to_100cm (m³/m³)",
    "soil_moisture_100_to_255cm (m³/m³)"
]

# Focus on the years around the detected change
df = df[df["time"].dt.year.isin([2023, 2024, 2025])].copy()

df["year_month"] = df["time"].dt.to_period("M")

print("\nMONTHLY SOIL MOISTURE VARIABILITY")
print("=" * 90)

for col in soil_columns:

    print(f"\nSOIL LAYER: {col}")

    result = df.groupby("year_month")[col].agg(
        mean="mean",
        std="std",
        unique_values="nunique",
        minimum="min",
        maximum="max"
    )

    print(result.round(5).to_string())

print("\nCHECK COMPLETED!")
