
import pandas as pd
import numpy as np
from pathlib import Path


# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_DIR
    / "environmental_model"
    / "preprocessing"
    / "combined_environmental_data.csv"
)

OUTPUT_DIR = (
    PROJECT_DIR
    / "environmental_model"
    / "preprocessing"
)

OUTPUT_FILE = OUTPUT_DIR / "soil_moisture_training_data.csv"


# ==========================================
# 2. MAIN FUNCTION
# ==========================================

def main():

    print("Loading combined environmental dataset...")

    df = pd.read_csv(INPUT_FILE)

    df["date"] = pd.to_datetime(df["date"])

    # Ensure chronological order
    df = df.sort_values("date").reset_index(drop=True)


    # ======================================
    # 3. DEFINE INPUT FEATURES
    # ======================================

    feature_columns = [
        "soil_moisture_0_7cm",
        "soil_moisture_7_28cm",
        "soil_moisture_28_100cm",
        "soil_moisture_100_255cm",
        "T2M",
        "T2M_MAX",
        "T2M_MIN",
        "RH2M",
        "WS2M",
        "PRECTOTCORR"
    ]


    # ======================================
    # 4. CREATE SEASONAL FEATURES
    # ======================================

    print("Creating seasonal features...")

    # Correct Pandas property: day_of_year
    day_of_year = df["date"].dt.day_of_year

    df["day_of_year_sin"] = np.sin(
        2 * np.pi * day_of_year / 365.25
    )

    df["day_of_year_cos"] = np.cos(
        2 * np.pi * day_of_year / 365.25
    )

    feature_columns.extend([
        "day_of_year_sin",
        "day_of_year_cos"
    ])


    # ======================================
    # 5. CREATE NEXT-DAY TARGET
    # ======================================

    print("Creating next-day soil-moisture target...")

    df["target_next_day"] = (
        df["soil_moisture_0_7cm"].shift(-1)
    )

    df["target_date"] = df["date"].shift(-1)


    # Remove final row because it has no
    # next-day target available
    df = df.dropna(
        subset=["target_next_day", "target_date"]
    ).copy()


    # ======================================
    # 6. CREATE FINAL TRAINING DATASET
    # ======================================

    training_df = df[
        ["date"]
        + feature_columns
        + ["target_date", "target_next_day"]
    ].copy()


    # ======================================
    # 7. VALIDATE TRAINING DATA
    # ======================================

    print("\nChecking training dataset...")

    print(
        "Total training records:",
        len(training_df)
    )

    print(
        "Input features:",
        len(feature_columns)
    )

    print(
        "Target:",
        "Next-day surface soil moisture (0-7 cm)"
    )

    print(
        "\nTarget date correctly follows input date:",
        (
            training_df["target_date"]
            == training_df["date"] + pd.Timedelta(days=1)
        ).all()
    )

    print("\nMissing values:")

    print(training_df.isna().sum())

    print("\nDuplicate dates:")

    print(training_df["date"].duplicated().sum())

    print("\nFirst five training records:")

    print(
        training_df.head().to_string(index=False)
    )


    # ======================================
    # 8. SAVE TRAINING DATASET
    # ======================================

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    training_df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("\nTraining dataset created successfully!")

    print("Saved file:", OUTPUT_FILE)


# ==========================================
# 9. EXECUTE PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
