
import pandas as pd

file_path = (
    "datasets/environmental/"
    "open-meteo-12.97N77.56E927m.csv"
)

print("Loading original hourly dataset...")

df = pd.read_csv(file_path, skiprows=2)

soil_columns = [
    "soil_moisture_0_to_7cm (m³/m³)",
    "soil_moisture_7_to_28cm (m³/m³)",
    "soil_moisture_28_to_100cm (m³/m³)",
    "soil_moisture_100_to_255cm (m³/m³)"
]

print("\nFULL DATASET SOIL DEPTH ANALYSIS")

for column in soil_columns:

    values = df[column]

    print("\n--------------------------------")
    print("Soil layer:", column)

    print("Unique values:", values.nunique())
    print("Minimum:", values.min())
    print("Maximum:", values.max())
    print("Mean:", round(values.mean(), 6))
    print("Standard deviation:", round(values.std(), 6))

    print("Percentage of most common value:")

    percentage = (
        values.value_counts(normalize=True).iloc[0] * 100
    )

    print(round(percentage, 2), "%")

print("\nANALYSIS COMPLETED!")
