
import joblib
import numpy as np
import pandas as pd

from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# ============================================================
# CROPSENTRY - UNSEEN 2026 ENVIRONMENTAL MODEL EVALUATION
# ============================================================

ROOT = Path(__file__).resolve().parents[3]

DATA_PATH = (
    ROOT / "environmental_model" / "preprocessing"
    / "updated_combined_era5land_environmental_data.csv"
)

MODEL_PATH = (
    ROOT / "environmental_model" / "saved_model"
    / "cropsentry_final_era5land_rf.pkl"
)

OUTPUT_DIR = ROOT / "environmental_model" / "training"

PREDICTIONS_PATH = OUTPUT_DIR / "era5land_2026_model_evaluation.csv"
MONTHLY_PATH = OUTPUT_DIR / "era5land_2026_monthly_performance.csv"

SOIL_COLUMNS = [
    "soil_moisture_0_to_7cm (m³/m³)",
    "soil_moisture_7_to_28cm (m³/m³)",
    "soil_moisture_28_to_100cm (m³/m³)",
    "soil_moisture_100_to_255cm (m³/m³)",
]

WEATHER_COLUMNS = [
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "WS2M",
    "PRECTOTCORR",
]

SURFACE_COLUMN = SOIL_COLUMNS[0]

FEATURE_COLUMNS = SOIL_COLUMNS + WEATHER_COLUMNS + [
    "day_of_year_sin",
    "day_of_year_cos",
    "rainfall_2day_total",
    "surface_moisture_change_1day",
]

SPIKE_THRESHOLD = 0.05


def calculate_metrics(actual, predicted):

    return {
        "Records": len(actual),
        "MAE": mean_absolute_error(actual, predicted),
        "RMSE": np.sqrt(mean_squared_error(actual, predicted)),
        "R2": r2_score(actual, predicted),
    }


def print_metrics(title, actual, predicted):

    metrics = calculate_metrics(actual, predicted)

    print(f"\n{title}")
    print("-" * 65)
    print("Records:", metrics["Records"])
    print(f"MAE:  {metrics['MAE']:.6f}")
    print(f"RMSE: {metrics['RMSE']:.6f}")
    print(f"R²:   {metrics['R2']:.6f}")

    return metrics


def main():

    print("=" * 75)
    print("CROPSENTRY - UNSEEN 2026 MODEL EVALUATION")
    print("=" * 75)

    # --------------------------------------------------------
    # 1. LOAD DATA
    # --------------------------------------------------------

    print("\nLoading updated environmental dataset...")

    data = pd.read_csv(DATA_PATH, parse_dates=["date"])
    data = data.sort_values("date").reset_index(drop=True)

    print("Total records:", len(data))
    print("Dataset range:",
          data["date"].min().date(), "to", data["date"].max().date())

    # --------------------------------------------------------
    # 2. LOAD SAVED MODEL
    # --------------------------------------------------------

    print("\nLoading final trained Random Forest model...")

    model = joblib.load(MODEL_PATH)

    print("Model loaded successfully.")
    print("Expected features:", model.n_features_in_)

    if model.n_features_in_ != len(FEATURE_COLUMNS):
        raise ValueError("Model feature count does not match.")

    # --------------------------------------------------------
    # 3. CREATE THE SAME 14 FEATURES USED IN TRAINING
    # --------------------------------------------------------

    print("\nPreparing model features...")

    data["day_of_year"] = data["date"].dt.day_of_year

    data["day_of_year_sin"] = np.sin(
        2 * np.pi * data["day_of_year"] / 365.25
    )

    data["day_of_year_cos"] = np.cos(
        2 * np.pi * data["day_of_year"] / 365.25
    )

    data["rainfall_2day_total"] = (
        data["PRECTOTCORR"]
        + data["PRECTOTCORR"].shift(1)
    )

    data["surface_moisture_change_1day"] = (
        data[SURFACE_COLUMN]
        - data[SURFACE_COLUMN].shift(1)
    )

    # --------------------------------------------------------
    # 4. CREATE NEXT-DAY ACTUAL TARGET
    # --------------------------------------------------------

    print("\nCreating next-day actual observations...")

    data["target_date"] = data["date"].shift(-1)
    data["actual_next_day"] = data[SURFACE_COLUMN].shift(-1)

    # Only use consecutive dates.
    consecutive = (
        data["target_date"] - data["date"]
    ).dt.days == 1

    data = data[consecutive].copy()

    # Evaluate only targets in 2026.
    evaluation = data[
        data["target_date"] >= pd.Timestamp("2026-01-01")
    ].copy()

    evaluation = evaluation.dropna(
        subset=FEATURE_COLUMNS + ["actual_next_day"]
    )

    if evaluation.empty:
        raise ValueError("No eligible 2026 evaluation records found.")

    print("Evaluation records:", len(evaluation))
    print("First target date:", evaluation["target_date"].min().date())
    print("Last target date:", evaluation["target_date"].max().date())

    # --------------------------------------------------------
    # 5. GENERATE MODEL AND PERSISTENCE PREDICTIONS
    # --------------------------------------------------------

    print("\nGenerating 2026 predictions...")

    X_test = evaluation[FEATURE_COLUMNS]

    evaluation["model_prediction"] = model.predict(X_test)

    # Persistence baseline:
    # Tomorrow's value is estimated as today's observed value.
    evaluation["persistence_prediction"] = (
        evaluation[SURFACE_COLUMN]
    )

    evaluation["absolute_error_model"] = (
        evaluation["actual_next_day"]
        - evaluation["model_prediction"]
    ).abs()

    evaluation["absolute_error_baseline"] = (
        evaluation["actual_next_day"]
        - evaluation["persistence_prediction"]
    ).abs()

    # --------------------------------------------------------
    # 6. OVERALL PERFORMANCE
    # --------------------------------------------------------

    actual = evaluation["actual_next_day"]
    predicted = evaluation["model_prediction"]
    baseline = evaluation["persistence_prediction"]

    model_metrics = print_metrics(
        "RANDOM FOREST MODEL - 2026",
        actual,
        predicted
    )

    baseline_metrics = print_metrics(
        "PERSISTENCE BASELINE - 2026",
        actual,
        baseline
    )

    mae_improvement = (
        (baseline_metrics["MAE"] - model_metrics["MAE"])
        / baseline_metrics["MAE"]
    ) * 100

    rmse_improvement = (
        (baseline_metrics["RMSE"] - model_metrics["RMSE"])
        / baseline_metrics["RMSE"]
    ) * 100

    print("\nMODEL COMPARISON")
    print("-" * 65)
    print(f"MAE improvement:  {mae_improvement:.2f}%")
    print(f"RMSE improvement: {rmse_improvement:.2f}%")

    # --------------------------------------------------------
    # 7. MONTHLY PERFORMANCE
    # --------------------------------------------------------

    print("\nMONTH-WISE PERFORMANCE")
    print("-" * 75)

    evaluation["month"] = (
        evaluation["target_date"].dt.to_period("M").astype(str)
    )

    monthly_results = []

    for month, group in evaluation.groupby("month"):

        actual_month = group["actual_next_day"]
        model_month = group["model_prediction"]
        baseline_month = group["persistence_prediction"]

        model_mae = mean_absolute_error(actual_month, model_month)
        baseline_mae = mean_absolute_error(actual_month, baseline_month)

        model_rmse = np.sqrt(
            mean_squared_error(actual_month, model_month)
        )

        baseline_rmse = np.sqrt(
            mean_squared_error(actual_month, baseline_month)
        )

        improvement = (
            (baseline_mae - model_mae) / baseline_mae * 100
            if baseline_mae != 0 else np.nan
        )

        monthly_results.append({
            "Month": month,
            "Records": len(group),
            "Model_MAE": model_mae,
            "Baseline_MAE": baseline_mae,
            "MAE_Improvement_Percent": improvement,
            "Model_RMSE": model_rmse,
            "Baseline_RMSE": baseline_rmse,
        })

    monthly_df = pd.DataFrame(monthly_results)

    print(
        monthly_df.round(6).to_string(index=False)
    )

    # --------------------------------------------------------
    # 8. SPIKE-DAY PERFORMANCE
    # --------------------------------------------------------

    print("\nSPIKE-DAY PERFORMANCE")
    print("-" * 75)

    # A spike is an actual next-day increase of at least 0.05.
    evaluation["actual_moisture_change"] = (
        evaluation["actual_next_day"]
        - evaluation[SURFACE_COLUMN]
    )

    evaluation["is_spike"] = (
        evaluation["actual_moisture_change"] >= SPIKE_THRESHOLD
    )

    spike_data = evaluation[evaluation["is_spike"]]
    non_spike_data = evaluation[~evaluation["is_spike"]]

    print("Spike threshold:", SPIKE_THRESHOLD)
    print("Spike records:", len(spike_data))
    print("Non-spike records:", len(non_spike_data))

    if len(spike_data) > 0:

        print_metrics(
            "MODEL - SPIKE DAYS",
            spike_data["actual_next_day"],
            spike_data["model_prediction"]
        )

        print_metrics(
            "BASELINE - SPIKE DAYS",
            spike_data["actual_next_day"],
            spike_data["persistence_prediction"]
        )

    else:
        print("No spike days found in the 2026 evaluation period.")

    if len(non_spike_data) > 0:

        print_metrics(
            "MODEL - NON-SPIKE DAYS",
            non_spike_data["actual_next_day"],
            non_spike_data["model_prediction"]
        )

    # --------------------------------------------------------
    # 9. SAVE EVALUATION RESULTS
    # --------------------------------------------------------

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    evaluation.to_csv(PREDICTIONS_PATH, index=False)
    monthly_df.to_csv(MONTHLY_PATH, index=False)

    print("\n" + "=" * 75)
    print("2026 EVALUATION COMPLETED")
    print("=" * 75)

    print("\nSaved prediction-level results:")
    print(PREDICTIONS_PATH)

    print("\nSaved monthly results:")
    print(MONTHLY_PATH)

    print("\nIMPORTANT:")
    print(
        "This evaluation measures agreement with ERA5-Land reanalysis "
        "observations, not independent field sensor measurements."
    )

    print(
        "The model was not retrained or modified during this evaluation."
    )

    print("=" * 75)


if __name__ == "__main__":
    main()
