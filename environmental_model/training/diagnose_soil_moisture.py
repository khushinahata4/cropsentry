
import pandas as pd
import numpy as np

from pathlib import Path

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

PREDICTIONS_FILE = (
    PROJECT_DIR
    / "environmental_model"
    / "saved_model"
    / "soil_moisture_test_predictions.csv"
)

OUTPUT_FILE = (
    PROJECT_DIR
    / "environmental_model"
    / "saved_model"
    / "yearly_error_analysis.csv"
)


# ==========================================
# 2. LOAD TEST PREDICTIONS
# ==========================================

def main():

    print("Loading test prediction results...")

    df = pd.read_csv(PREDICTIONS_FILE)

    df["target_date"] = pd.to_datetime(df["target_date"])

    print("Records loaded:", len(df))


    # ======================================
    # 3. CALCULATE PREDICTION ERRORS
    # ======================================

    df["model_error"] = (
        df["actual_soil_moisture"]
        - df["predicted_soil_moisture"]
    )

    df["baseline_error"] = (
        df["actual_soil_moisture"]
        - df["baseline_prediction"]
    )

    df["model_absolute_error"] = df["model_error"].abs()

    df["baseline_absolute_error"] = df["baseline_error"].abs()


    # ======================================
    # 4. OVERALL TEST PERFORMANCE
    # ======================================

    print("\nOVERALL TEST PERFORMANCE")

    for name, prediction_column in [
        ("Random Forest", "predicted_soil_moisture"),
        ("Baseline", "baseline_prediction")
    ]:

        actual = df["actual_soil_moisture"]

        predicted = df[prediction_column]

        print(f"\n{name}")

        print(
            "MAE:",
            round(mean_absolute_error(actual, predicted), 6)
        )

        print(
            "RMSE:",
            round(
                np.sqrt(mean_squared_error(actual, predicted)),
                6
            )
        )

        print(
            "R2:",
            round(r2_score(actual, predicted), 6)
        )


    # ======================================
    # 5. YEAR-WISE PERFORMANCE
    # ======================================

    print("\nYEAR-WISE PERFORMANCE")

    df["year"] = df["target_date"].dt.year

    yearly_results = []

    for year, group in df.groupby("year"):

        actual = group["actual_soil_moisture"]

        predicted = group["predicted_soil_moisture"]

        baseline = group["baseline_prediction"]

        model_mae = mean_absolute_error(
            actual,
            predicted
        )

        baseline_mae = mean_absolute_error(
            actual,
            baseline
        )

        model_rmse = np.sqrt(
            mean_squared_error(actual, predicted)
        )

        baseline_rmse = np.sqrt(
            mean_squared_error(actual, baseline)
        )

        yearly_results.append({

            "year": int(year),

            "records": len(group),

            "actual_mean": actual.mean(),

            "actual_std": actual.std(),

            "model_MAE": model_mae,

            "baseline_MAE": baseline_mae,

            "model_RMSE": model_rmse,

            "baseline_RMSE": baseline_rmse,

            "model_bias": (
                predicted - actual
            ).mean()

        })

    yearly_df = pd.DataFrame(yearly_results)

    print(
        yearly_df.round(6).to_string(index=False)
    )


    # ======================================
    # 6. PREDICTION RANGE CHECK
    # ======================================

    print("\nPREDICTION RANGE CHECK")

    print("\nActual soil moisture:")

    print(
        df["actual_soil_moisture"].describe()
    )

    print("\nRandom Forest predictions:")

    print(
        df["predicted_soil_moisture"].describe()
    )

    print("\nBaseline predictions:")

    print(
        df["baseline_prediction"].describe()
    )


    # ======================================
    # 7. MODEL BIAS
    # ======================================

    print("\nMODEL BIAS")

    print(
        "Random Forest average bias:",
        round(df["model_error"].mean(), 6)
    )

    print(
        "Baseline average bias:",
        round(df["baseline_error"].mean(), 6)
    )

    print(
        "\nPositive model bias means the model "
        "is underpredicting on average."
    )


    # ======================================
    # 8. SAVE ANALYSIS
    # ======================================

    yearly_df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("\nYearly analysis saved successfully!")

    print("File:", OUTPUT_FILE)


# ==========================================
# 9. EXECUTE PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
