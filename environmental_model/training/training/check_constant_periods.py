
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

print("CHECKING CONSECUTIVE CONSTANT-VALUE PERIODS...")

for col in soil_columns:

    # A new group starts whenever the value changes
    groups = df[col].ne(df[col].shift()).cumsum()

    runs = (
        df.groupby(groups)
        .agg(
            value=(col, "first"),
            start=("time", "first"),
            end=("time", "last"),
            hours=(col, "size")
        )
    )

    # Keep periods lasting at least 48 hours
    long_runs = runs[runs["hours"] >= 48]

    print(f"\nSOIL LAYER: {col}")
    print("Number of constant periods lasting 48+ hours:",
          len(long_runs))

    if not long_runs.empty:
        print(
            long_runs.sort_values(
                "hours", ascending=False
            ).head(10).to_string(index=False)
        )

print("\nCHECK COMPLETED!")
