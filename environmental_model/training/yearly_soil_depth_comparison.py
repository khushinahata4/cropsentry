
import pandas as pd

file_path = (
    "datasets/environmental/"
    "open-meteo-12.97N77.56E927m.csv"
)

print("Loading original hourly dataset...")

df = pd.read_csv(file_path, skiprows=2)

df["time"] = pd.to_datetime(df["time"])

df["year"] = df["time"].dt.year

soil_columns = [
    "soil_moisture_0_to_7cm (m³/m³)",
    "soil_moisture_7_to_28cm (m³/m³)",
    "soil_moisture_28_to_100cm (m³/m³)",
    "soil_moisture_100_to_255cm (m³/m³)"
]

yearly = df.groupby("year")[soil_columns].mean()

print("\nYEAR-WISE SOIL MOISTURE AT ALL DEPTHS")

print(yearly.round(5).to_string())

print("\nYEAR-WISE SURFACE MOISTURE CHANGE (%)")

surface = soil_columns[0]

for year in yearly.index:
    if year > yearly.index.min():
        previous = yearly.loc[year - 1, surface]
        current = yearly.loc[year, surface]

        change = ((current - previous) / previous) * 100

        print(f"{year}: {change:.2f}%")

print("\nANALYSIS COMPLETED!")
