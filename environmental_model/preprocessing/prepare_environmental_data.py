
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

SOIL_FILE = (
    PROJECT_DIR
    / "datasets"
    / "environmental"
    / "open-meteo-12.97N77.56E927m.csv"
)

OUTPUT_DIR = (
    PROJECT_DIR
    / "environmental_model"
    / "preprocessing"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "daily_soil_moisture.csv"


# ==========================================
# 2. MAIN PREPROCESSING FUNCTION
# ==========================================

def main():

    print("Loading soil-moisture dataset...")

    # Read CSV and skip the two metadata rows
    df = pd.read_csv(SOIL_FILE, skiprows=2)

    # ======================================
    # 3. CONVERT TIMESTAMPS
    # ======================================

    print("Converting timestamps to local solar time...")

    # Open-Meteo timestamps are in GMT (UTC).
    # NASA POWER LST for Bengaluru's longitude
    # uses UTC+5:00.

    df["time"] = (
        pd.to_datetime(df["time"])
        + pd.Timedelta(hours=5)
    )

    # Extract date
    df["date"] = df["time"].dt.date

    # ======================================
    # 4. SELECT SOIL-MOISTURE VARIABLES
    # ======================================

    soil_columns = [
        "soil_moisture_0_to_7cm (m³/m³)",
        "soil_moisture_7_to_28cm (m³/m³)",
        "soil_moisture_28_to_100cm (m³/m³)",
        "soil_moisture_100_to_255cm (m³/m³)"
    ]

    # ======================================
    # 5. CONVERT HOURLY DATA TO DAILY DATA
    # ======================================

    print("Calculating daily soil-moisture averages...")

    daily_df = (
        df.groupby("date")[soil_columns]
        .mean()
        .reset_index()
    )

    # Remove incomplete first and last days
    daily_df = daily_df.iloc[1:-1].copy()

    # ======================================
    # 6. RENAME COLUMNS
    # ======================================

    daily_df.columns = [
        "date",
        "soil_moisture_0_7cm",
        "soil_moisture_7_28cm",
        "soil_moisture_28_100cm",
        "soil_moisture_100_255cm"
    ]

    daily_df["date"] = pd.to_datetime(daily_df["date"])

    # ======================================
    # 7. CHECK DATA QUALITY
    # ======================================

    print("\nChecking processed data...")

    print("Total daily records:", len(daily_df))

    print("Start date:", daily_df["date"].min())

    print("End date:", daily_df["date"].max())

    print("\nMissing values:")
    print(daily_df.isna().sum())

    print(
        "\nDuplicate dates:",
        daily_df["date"].duplicated().sum()
    )

    print("\nFirst five records:")
    print(daily_df.head().to_string(index=False))

    # ======================================
    # 8. SAVE PROCESSED DATASET
    # ======================================

    daily_df.to_csv(OUTPUT_FILE, index=False)

    print("\nPreprocessing completed successfully!")

    print("Saved file:", OUTPUT_FILE)


# ==========================================
# 9. RUN PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
