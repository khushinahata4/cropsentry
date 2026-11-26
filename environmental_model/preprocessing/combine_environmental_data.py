
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

SOIL_FILE = (
    PROJECT_DIR
    / "environmental_model"
    / "preprocessing"
    / "daily_soil_moisture.csv"
)

WEATHER_FILE = (
    PROJECT_DIR
    / "datasets"
    / "environmental"
    / "POWER_Point_Daily_20150101_20251231_012d97N_077d58E_LST.csv"
)

OUTPUT_DIR = (
    PROJECT_DIR
    / "environmental_model"
    / "preprocessing"
)

OUTPUT_FILE = OUTPUT_DIR / "combined_environmental_data.csv"


# ==========================================
# 2. LOAD DATASETS
# ==========================================

def main():

    print("Loading soil-moisture data...")
    soil_df = pd.read_csv(SOIL_FILE)

    print("Loading NASA POWER weather data...")
    weather_df = pd.read_csv(WEATHER_FILE, skiprows=14)

    # ======================================
    # 3. PREPARE DATE COLUMN
    # ======================================

    soil_df["date"] = pd.to_datetime(soil_df["date"])

    weather_df["date"] = pd.to_datetime(
        weather_df["YEAR"].astype(str)
        + weather_df["DOY"].astype(str).str.zfill(3),
        format="%Y%j"
    )

    # ======================================
    # 4. SELECT WEATHER VARIABLES
    # ======================================

    weather_columns = [
        "date",
        "T2M",
        "T2M_MAX",
        "T2M_MIN",
        "RH2M",
        "WS2M",
        "PRECTOTCORR"
    ]

    weather_df = weather_df[weather_columns].copy()

    # ======================================
    # 5. MERGE BOTH DATASETS
    # ======================================

    print("\nCombining datasets...")

    combined_df = pd.merge(
        soil_df,
        weather_df,
        on="date",
        how="inner",
        validate="one_to_one"
    )

    combined_df = combined_df.sort_values("date").reset_index(drop=True)

    # ======================================
    # 6. DATA QUALITY CHECKS
    # ======================================

    print("\nChecking combined dataset...")

    print("Total records:", len(combined_df))

    print("Start date:", combined_df["date"].min())

    print("End date:", combined_df["date"].max())

    print("\nMissing values:")
    print(combined_df.isna().sum())

    print(
        "\nDuplicate dates:",
        combined_df["date"].duplicated().sum()
    )

    print("\nCombined columns:")
    print(combined_df.columns.tolist())

    print("\nFirst five records:")
    print(combined_df.head().to_string(index=False))

    # ======================================
    # 7. SAVE COMBINED DATASET
    # ======================================

    combined_df.to_csv(OUTPUT_FILE, index=False)

    print("\nDataset combination completed!")

    print("Saved file:", OUTPUT_FILE)


# ==========================================
# 8. RUN PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
