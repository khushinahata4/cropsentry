
import os
import numpy as np
import pandas as pd

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

print("=" * 70)
print("CROPSENTRY - YEAR-WISE ERA5-LAND MODEL EVALUATION")
print("=" * 70)

# Load test predictions
file_path = (
    "environmental_model/training/"
    "era5land_test_predictions.csv"
)

df = pd.read_csv(file_path, parse_dates=["date", "target_date"])

# Identify prediction years using target date
df["year"] = df["target_date"].dt.year

results = []

print("\nEvaluating model performance year by year...")

for year, group in df.groupby("year"):

    actual = group["actual_soil_moisture"]
    predicted = group["predicted_soil_moisture"]
    baseline = group["persistence_prediction"]

    model_mae = mean_absolute_error(actual, predicted)
    model_rmse = np.sqrt(mean_squared_error(actual, predicted))
    model_r2 = r2_score(actual, predicted)

    baseline_mae = mean_absolute_error(actual, baseline)
    baseline_rmse = np.sqrt(mean_squared_error(actual, baseline))

    improvement = (
        (baseline_mae - model_mae) / baseline_mae
    ) * 100

    bias = (predicted - actual).mean()

    results.append({
        "Year": year,
        "Records": len(group),
        "Model_MAE": model_mae,
        "Baseline_MAE": baseline_mae,
        "MAE_Improvement_Percent": improvement,
        "Model_RMSE": model_rmse,
        "Baseline_RMSE": baseline_rmse,
        "Model_R2": model_r2,
        "Prediction_Bias": bias
    })

# Display results
results_df = pd.DataFrame(results)

print("\n" + "=" * 70)
print("YEAR-WISE PERFORMANCE")
print("=" * 70)

print(results_df.round(6).to_string(index=False))

# Prediction range check
print("\n" + "=" * 70)
print("PREDICTION RANGE CHECK")
print("=" * 70)

print(
    "Minimum prediction:",
    round(df["predicted_soil_moisture"].min(), 6)
)

print(
    "Maximum prediction:",
    round(df["predicted_soil_moisture"].max(), 6)
)

print(
    "Minimum actual value:",
    round(df["actual_soil_moisture"].min(), 6)
)

print(
    "Maximum actual value:",
    round(df["actual_soil_moisture"].max(), 6)
)

print(
    "Predictions outside physical range [0, 1]:",
    (
        (df["predicted_soil_moisture"] < 0) |
        (df["predicted_soil_moisture"] > 1)
    ).sum()
)

# Save yearly evaluation
output_path = (
    "environmental_model/training/"
    "era5land_yearly_evaluation.csv"
)

results_df.to_csv(output_path, index=False)

print("\n" + "=" * 70)
print("YEAR-WISE EVALUATION COMPLETED")
print("=" * 70)

print("Saved:", output_path)
