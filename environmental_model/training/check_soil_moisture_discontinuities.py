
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

# Calculate hourly changes
for col in soil_columns:
    df[col + "_change"] = df[col].diff().abs()

print("\nLARGEST HOURLY CHANGES IN EACH SOIL LAYER")

for col in soil_columns:
    change_col = col + "_change"

    print(f"\n{col}")

    largest = df.nlargest(10, change_col)[
        ["time", col, change_col]
    ]

    print(largest.to_string(index=False))

print("\nCHECK COMPLETED!")
