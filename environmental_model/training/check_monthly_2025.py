
import pandas as pd

file_path = (
    "environmental_model/preprocessing/"
    "combined_environmental_data.csv"
)

print("Loading environmental dataset...")
df = pd.read_csv(file_path)

df["date"] = pd.to_datetime(df["date"])

# Keep only 2024 and 2025
df = df[df["date"].dt.year.isin([2024, 2025])].copy()

# Extract year and month
df["year"] = df["date"].dt.year
df["month"] = df["date"].dt.month

# Monthly averages
monthly = df.groupby(["year", "month"]).agg(
    soil_moisture_mean=(
        "soil_moisture_0_7cm",
        "mean"
    ),
    rainfall_mean=("PRECTOTCORR", "mean"),
    humidity_mean=("RH2M", "mean"),
    temperature_mean=("T2M", "mean"),
    records=("date", "count")
)

print("\nMONTHLY ENVIRONMENTAL COMPARISON: 2024 vs 2025")
print(monthly.round(4).to_string())

print("\nCHECK COMPLETED!")
