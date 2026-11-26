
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

print("\nSURFACE SOIL MOISTURE DISTRIBUTION")

for year in [2023, 2024, 2025]:

    values = df.loc[df["year"] == year, surface]

    print(f"\nYEAR: {year}")

    print("Count:", len(values))
    print("Mean:", round(values.mean(), 5))
    print("Median:", round(values.median(), 5))
    print("Standard deviation:", round(values.std(), 5))
    print("25th percentile:", round(values.quantile(0.25), 5))
    print("75th percentile:", round(values.quantile(0.75), 5))
    print("Minimum:", round(values.min(), 5))
    print("Maximum:", round(values.max(), 5))

print("\nANALYSIS COMPLETED!")
