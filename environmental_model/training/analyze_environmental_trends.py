
import pandas as pd
from pathlib import Path


# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

DATA_FILE = (
    PROJECT_DIR
    / "environmental_model"
    / "preprocessing"
    / "combined_environmental_data.csv"
)


# ==========================================
# 2. LOAD DATASET
# ==========================================

def main():

    print("Loading environmental dataset...")

    df = pd.read_csv(DATA_FILE)

    df["date"] = pd.to_datetime(df["date"])

    df["year"] = df["date"].dt.year

    print("Records loaded:", len(df))


    # ======================================
    # 3. YEAR-WISE SOIL MOISTURE STATISTICS
    # ======================================

    print("\nYEAR-WISE SOIL MOISTURE STATISTICS")

    yearly = df.groupby("year").agg({

        "soil_moisture_0_7cm": [
            "mean",
            "std",
            "min",
            "max"
        ],

        "PRECTOTCORR": [
            "mean",
            "sum"
        ],

        "RH2M": "mean",

        "T2M": "mean"

    })

    print(yearly.round(4).to_string())


    # ======================================
    # 4. PERIOD-WISE COMPARISON
    # ======================================

    print("\nPERIOD-WISE COMPARISON")

    periods = {

        "2015-2022": (2015, 2022),

        "2023-2024": (2023, 2024),

        "2025": (2025, 2025)

    }

    for name, (start, end) in periods.items():

        subset = df[
            (df["year"] >= start)
            & (df["year"] <= end)
        ]

        print(f"\n{name}")

        print(
            "Records:",
            len(subset)
        )

        print(
            "Average soil moisture:",
            round(
                subset["soil_moisture_0_7cm"].mean(),
                6
            )
        )

        print(
            "Soil moisture standard deviation:",
            round(
                subset["soil_moisture_0_7cm"].std(),
                6
            )
        )

        print(
            "Average rainfall:",
            round(
                subset["PRECTOTCORR"].mean(),
                6
            )
        )

        print(
            "Total rainfall:",
            round(
                subset["PRECTOTCORR"].sum(),
                2
            )
        )

        print(
            "Average humidity:",
            round(
                subset["RH2M"].mean(),
                4
            )
        )

        print(
            "Average temperature:",
            round(
                subset["T2M"].mean(),
                4
            )
        )


    # ======================================
    # 5. MONTH-WISE SOIL MOISTURE
    # ======================================

    print("\nMONTH-WISE SOIL MOISTURE")

    df["month"] = df["date"].dt.month

    monthly = df.groupby("month")[
        "soil_moisture_0_7cm"
    ].mean()

    print(monthly.round(4).to_string())


    # ======================================
    # 6. COMPLETION
    # ======================================

    print("\nENVIRONMENTAL TREND ANALYSIS COMPLETED!")


# ==========================================
# 7. EXECUTE PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
