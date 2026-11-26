
import pandas as pd

file_path = (
    "environmental_model/preprocessing/"
    "combined_environmental_data.csv"
)

print("Loading environmental dataset...")

df = pd.read_csv(file_path)
df["date"] = pd.to_datetime(df["date"])

# Select dates around the year boundary
start_date = "2024-12-20"
end_date = "2025-01-15"

sample = df[
    (df["date"] >= start_date) &
    (df["date"] <= end_date)
].copy()

columns = [
    "date",
    "soil_moisture_0_7cm",
    "soil_moisture_7_28cm",
    "soil_moisture_28_100cm",
    "soil_moisture_100_255cm",
    "PRECTOTCORR",
    "RH2M",
    "T2M"
]

print("\nDAILY DATA AROUND THE 2025 YEAR BOUNDARY")
print(sample[columns].to_string(index=False))

print("\nCHECK COMPLETED!")
