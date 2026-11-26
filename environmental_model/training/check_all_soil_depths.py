
import pandas as pd

file_path = (
    "environmental_model/preprocessing/"
    "combined_environmental_data.csv"
)

print("Loading environmental dataset...")

df = pd.read_csv(file_path)
df["date"] = pd.to_datetime(df["date"])

soil_columns = [
    "soil_moisture_0_7cm",
    "soil_moisture_7_28cm",
    "soil_moisture_28_100cm",
    "soil_moisture_100_255cm"
]

df["year"] = df["date"].dt.year

# Compare average soil moisture for 2024 and 2025
comparison = df[df["year"].isin([2024, 2025])]

result = comparison.groupby("year")[soil_columns].mean()

print("\nSOIL MOISTURE COMPARISON: 2024 vs 2025")
print(result.round(5).to_string())

print("\nPERCENTAGE CHANGE IN 2025")

for column in soil_columns:
    value_2024 = result.loc[2024, column]
    value_2025 = result.loc[2025, column]

    change = (
        (value_2025 - value_2024)
        / value_2024
    ) * 100

    print(f"{column}: {change:.2f}%")

print("\nCHECK COMPLETED!")
