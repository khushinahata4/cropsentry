
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

print("=" * 70)
print("CROPSENTRY - ERA5-LAND RESIDUAL ERROR ANALYSIS")
print("=" * 70)

# Project paths
project_root = Path(__file__).resolve().parents[3]

predictions_path = (
    project_root
    / "environmental_model"
    / "training"
    / "era5land_test_predictions.csv"
)

# Load test predictions
print("\nLoading test predictions...")

df = pd.read_csv(
    predictions_path,
    parse_dates=["date", "target_date"]
)

required_columns = [
    "target_date",
    "actual_soil_moisture",
    "predicted_soil_moisture",
    "persistence_prediction"
]

for col in required_columns:
    if col not in df.columns:
        raise ValueError(f"Missing column: {col}")

print("Records loaded:", len(df))

# Remove incomplete records if any
df = df.dropna(subset=required_columns).copy()

# Calculate prediction errors
df["residual"] = (
    df["predicted_soil_moisture"]
    - df["actual_soil_moisture"]
)

df["absolute_error"] = df["residual"].abs()

df["squared_error"] = df["residual"] ** 2

df["baseline_absolute_error"] = (
    df["persistence_prediction"]
    - df["actual_soil_moisture"]
).abs()

df["month"] = df["target_date"].dt.month

# --------------------------------------------------
# 1. OVERALL MODEL PERFORMANCE
# --------------------------------------------------

actual = df["actual_soil_moisture"]
predicted = df["predicted_soil_moisture"]
baseline = df["persistence_prediction"]

model_mae = mean_absolute_error(actual, predicted)

model_rmse = np.sqrt(
    mean_squared_error(actual, predicted)
)

model_r2 = r2_score(actual, predicted)

baseline_mae = mean_absolute_error(actual, baseline)

baseline_rmse = np.sqrt(
    mean_squared_error(actual, baseline)
)

improvement = (
    (baseline_mae - model_mae) / baseline_mae
) * 100

bias = df["residual"].mean()

print("\n" + "=" * 70)
print("OVERALL PERFORMANCE")
print("=" * 70)

print("Test records:", len(df))
print(f"Model MAE: {model_mae:.6f}")
print(f"Baseline MAE: {baseline_mae:.6f}")
print(f"Model RMSE: {model_rmse:.6f}")
print(f"Baseline RMSE: {baseline_rmse:.6f}")
print(f"Model R2: {model_r2:.6f}")
print(f"Prediction bias: {bias:.6f}")
print(f"MAE improvement: {improvement:.2f}%")

# --------------------------------------------------
# 2. ERROR DISTRIBUTION
# --------------------------------------------------

print("\n" + "=" * 70)
print("ERROR DISTRIBUTION")
print("=" * 70)

print(
    "Mean absolute error:",
    round(df["absolute_error"].mean(), 6)
)

print(
    "Median absolute error:",
    round(df["absolute_error"].median(), 6)
)

print(
    "90th percentile error:",
    round(df["absolute_error"].quantile(0.90), 6)
)

print(
    "95th percentile error:",
    round(df["absolute_error"].quantile(0.95), 6)
)

print(
    "Maximum absolute error:",
    round(df["absolute_error"].max(), 6)
)

print(
    "Overpredictions:",
    int((df["residual"] > 0).sum())
)

print(
    "Underpredictions:",
    int((df["residual"] < 0).sum())
)

# --------------------------------------------------
# 3. MONTH-WISE PERFORMANCE
# --------------------------------------------------

monthly = df.groupby("month").agg(
    Records=("absolute_error", "count"),
    Model_MAE=("absolute_error", "mean"),
    Baseline_MAE=("baseline_absolute_error", "mean"),
    Mean_Bias=("residual", "mean")
).reset_index()

monthly["MAE_Improvement_Percent"] = (
    (monthly["Baseline_MAE"] - monthly["Model_MAE"])
    / monthly["Baseline_MAE"]
) * 100

print("\n" + "=" * 70)
print("MONTH-WISE PERFORMANCE")
print("=" * 70)

print(
    monthly.round(6).to_string(index=False)
)

# --------------------------------------------------
# 4. WORST 10 PREDICTIONS
# --------------------------------------------------

worst = df.nlargest(10, "absolute_error")[
    [
        "target_date",
        "actual_soil_moisture",
        "predicted_soil_moisture",
        "residual",
        "absolute_error"
    ]
]

print("\n" + "=" * 70)
print("10 LARGEST PREDICTION ERRORS")
print("=" * 70)

print(worst.round(6).to_string(index=False))

# --------------------------------------------------
# 5. SAVE RESULTS
# --------------------------------------------------

residual_path = (
    project_root
    / "environmental_model"
    / "training"
    / "era5land_residual_analysis.csv"
)

monthly_path = (
    project_root
    / "environmental_model"
    / "training"
    / "era5land_monthly_performance.csv"
)

df.to_csv(residual_path, index=False)

monthly.to_csv(monthly_path, index=False)

print("\nSaved residual analysis:")
print(residual_path)

print("\nSaved monthly performance:")
print(monthly_path)

print("\n" + "=" * 70)
print("RESIDUAL ANALYSIS COMPLETED")
print("=" * 70)
