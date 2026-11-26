
import os
import json
import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import (
    RandomForestRegressor,
    ExtraTreesRegressor,
    GradientBoostingRegressor,
    HistGradientBoostingRegressor
)

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

print("=" * 70)
print("CROPSENTRY - ERA5-LAND ENVIRONMENTAL MODEL TRAINING")
print("=" * 70)

# ------------------------------------------------------------
# 1. FILE PATHS
# ------------------------------------------------------------

data_path = (
    "environmental_model/preprocessing/"
    "era5land_soil_moisture_training_data.csv"
)

output_folder = "environmental_model/saved_model"
training_folder = "environmental_model/training"

os.makedirs(output_folder, exist_ok=True)
os.makedirs(training_folder, exist_ok=True)

# ------------------------------------------------------------
# 2. LOAD DATASET
# ------------------------------------------------------------

print("\nLoading ERA5-Land training dataset...")

df = pd.read_csv(data_path, parse_dates=["date", "target_date"])

print("Total records:", len(df))

# ------------------------------------------------------------
# 3. DEFINE FEATURES AND TARGET
# ------------------------------------------------------------

feature_columns = [
    "soil_moisture_0_to_7cm (m³/m³)",
    "soil_moisture_7_to_28cm (m³/m³)",
    "soil_moisture_28_to_100cm (m³/m³)",
    "soil_moisture_100_to_255cm (m³/m³)",
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "WS2M",
    "PRECTOTCORR",
    "day_of_year_sin",
    "day_of_year_cos"
]

target_column = "target_next_day"

X = df[feature_columns]
y = df[target_column]

# ------------------------------------------------------------
# 4. CHRONOLOGICAL TRAIN / VALIDATION / TEST SPLIT
# ------------------------------------------------------------

print("\nSplitting data chronologically...")

total = len(df)

train_end = int(total * 0.70)
validation_end = int(total * 0.80)

X_train = X.iloc[:train_end]
y_train = y.iloc[:train_end]

X_val = X.iloc[train_end:validation_end]
y_val = y.iloc[train_end:validation_end]

X_test = X.iloc[validation_end:]
y_test = y.iloc[validation_end:]

print("\nDataset split:")
print("Training records:", len(X_train))
print("Validation records:", len(X_val))
print("Testing records:", len(X_test))

print("\nDate ranges:")
print(
    "Training:",
    df["date"].iloc[0].date(),
    "to",
    df["date"].iloc[train_end - 1].date()
)

print(
    "Validation:",
    df["date"].iloc[train_end].date(),
    "to",
    df["date"].iloc[validation_end - 1].date()
)

print(
    "Testing:",
    df["date"].iloc[validation_end].date(),
    "to",
    df["date"].iloc[-1].date()
)

# ------------------------------------------------------------
# 5. DEFINE MODELS
# ------------------------------------------------------------

models = {
    "Random Forest": RandomForestRegressor(
        n_estimators=300,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    ),

    "Extra Trees": ExtraTreesRegressor(
        n_estimators=300,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    ),

    "Gradient Boosting": GradientBoostingRegressor(
        n_estimators=200,
        learning_rate=0.05,
        max_depth=3,
        random_state=42
    ),

    "Hist Gradient Boosting": HistGradientBoostingRegressor(
        max_iter=200,
        learning_rate=0.05,
        max_leaf_nodes=20,
        random_state=42
    )
}

# ------------------------------------------------------------
# 6. TRAIN AND VALIDATE MODELS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("MODEL TRAINING AND VALIDATION")
print("=" * 70)

validation_results = []
trained_models = {}

for name, model in models.items():

    print(f"\nTraining {name}...")

    model.fit(X_train, y_train)

    predictions = model.predict(X_val)

    mae = mean_absolute_error(y_val, predictions)

    rmse = np.sqrt(mean_squared_error(y_val, predictions))

    r2 = r2_score(y_val, predictions)

    validation_results.append({
        "Model": name,
        "Validation_MAE": mae,
        "Validation_RMSE": rmse,
        "Validation_R2": r2
    })

    trained_models[name] = model

    print("Validation MAE:", round(mae, 6))
    print("Validation RMSE:", round(rmse, 6))
    print("Validation R2:", round(r2, 6))

validation_df = pd.DataFrame(validation_results)

validation_df = validation_df.sort_values(
    "Validation_MAE"
).reset_index(drop=True)

print("\nVALIDATION COMPARISON:")
print(validation_df.to_string(index=False))

# ------------------------------------------------------------
# 7. SELECT BEST MODEL USING VALIDATION MAE
# ------------------------------------------------------------

best_model_name = validation_df.iloc[0]["Model"]
best_model = trained_models[best_model_name]

print("\nSelected model:", best_model_name)

# ------------------------------------------------------------
# 8. TEST AGAINST PERSISTENCE BASELINE
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("FINAL TEST EVALUATION")
print("=" * 70)

test_predictions = best_model.predict(X_test)

# Persistence baseline: tomorrow equals today's surface moisture
baseline_predictions = X_test[
    "soil_moisture_0_to_7cm (m³/m³)"
].to_numpy()

model_mae = mean_absolute_error(y_test, test_predictions)
model_rmse = np.sqrt(mean_squared_error(y_test, test_predictions))
model_r2 = r2_score(y_test, test_predictions)

baseline_mae = mean_absolute_error(
    y_test, baseline_predictions
)

baseline_rmse = np.sqrt(
    mean_squared_error(y_test, baseline_predictions)
)

baseline_r2 = r2_score(y_test, baseline_predictions)

print("\nSELECTED MODEL:", best_model_name)

print("\nModel results:")
print("Test MAE:", round(model_mae, 6))
print("Test RMSE:", round(model_rmse, 6))
print("Test R2:", round(model_r2, 6))

print("\nPersistence baseline results:")
print("Baseline MAE:", round(baseline_mae, 6))
print("Baseline RMSE:", round(baseline_rmse, 6))
print("Baseline R2:", round(baseline_r2, 6))

beats_baseline = model_mae < baseline_mae

print("\nBeats persistence baseline:", beats_baseline)

# ------------------------------------------------------------
# 9. SAVE TEST PREDICTIONS
# ------------------------------------------------------------

prediction_df = pd.DataFrame({
    "date": df["date"].iloc[validation_end:].values,
    "target_date": df["target_date"].iloc[validation_end:].values,
    "actual_soil_moisture": y_test.values,
    "predicted_soil_moisture": test_predictions,
    "persistence_prediction": baseline_predictions
})

prediction_path = os.path.join(
    training_folder,
    "era5land_test_predictions.csv"
)

prediction_df.to_csv(prediction_path, index=False)

# ------------------------------------------------------------
# 10. SAVE FEATURE IMPORTANCE WHEN AVAILABLE
# ------------------------------------------------------------

if hasattr(best_model, "feature_importances_"):

    importance_df = pd.DataFrame({
        "Feature": feature_columns,
        "Importance": best_model.feature_importances_
    })

    importance_df = importance_df.sort_values(
        "Importance",
        ascending=False
    )

    importance_path = os.path.join(
        training_folder,
        "era5land_feature_importance.csv"
    )

    importance_df.to_csv(importance_path, index=False)

    print("\nFeature importance:")
    print(importance_df.to_string(index=False))

# ------------------------------------------------------------
# 11. SAVE METRICS
# ------------------------------------------------------------

metrics = {
    "selected_model": best_model_name,
    "validation_results": validation_results,
    "test_mae": float(model_mae),
    "test_rmse": float(model_rmse),
    "test_r2": float(model_r2),
    "baseline_mae": float(baseline_mae),
    "baseline_rmse": float(baseline_rmse),
    "baseline_r2": float(baseline_r2),
    "beats_baseline": bool(beats_baseline),
    "training_records": len(X_train),
    "validation_records": len(X_val),
    "testing_records": len(X_test),
    "features": feature_columns
}

metrics_path = os.path.join(
    output_folder,
    "era5land_soil_moisture_metrics.json"
)

with open(metrics_path, "w", encoding="utf-8") as file:
    json.dump(metrics, file, indent=4)

# ------------------------------------------------------------
# 12. SAVE SELECTED MODEL
# ------------------------------------------------------------

model_path = os.path.join(
    output_folder,
    "era5land_soil_moisture_model.pkl"
)

joblib.dump(best_model, model_path)

print("\n" + "=" * 70)
print("ERA5-LAND MODEL TRAINING COMPLETED")
print("=" * 70)

print("Selected model:", best_model_name)
print("Model saved:", model_path)
print("Metrics saved:", metrics_path)
print("Predictions saved:", prediction_path)

print("\nFinal baseline comparison:")
print("Model MAE:", round(model_mae, 6))
print("Baseline MAE:", round(baseline_mae, 6))
print("Beats baseline:", beats_baseline)

print("=" * 70)
