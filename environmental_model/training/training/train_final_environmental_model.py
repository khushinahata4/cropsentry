
import json
import joblib
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.base import clone

# ============================================================
# CROPSENTRY - FINAL ENVIRONMENTAL MODEL TRAINING
# ============================================================

ROOT_DIR = Path(__file__).resolve().parents[3]

DATA_PATH = (
    ROOT_DIR
    / "environmental_model"
    / "preprocessing"
    / "era5land_soil_moisture_training_data.csv"
)

EXPERIMENTAL_MODEL_PATH = (
    ROOT_DIR
    / "environmental_model"
    / "saved_model"
    / "era5land_spike_aware_experimental.pkl"
)

FINAL_MODEL_PATH = (
    ROOT_DIR
    / "environmental_model"
    / "saved_model"
    / "cropsentry_final_era5land_rf.pkl"
)

METADATA_PATH = (
    ROOT_DIR
    / "environmental_model"
    / "saved_model"
    / "cropsentry_final_era5land_metadata.json"
)

IMPORTANCE_PATH = (
    ROOT_DIR
    / "environmental_model"
    / "saved_model"
    / "cropsentry_final_feature_importance.csv"
)

print("=" * 70)
print("CROPSENTRY - FINAL ENVIRONMENTAL MODEL TRAINING")
print("=" * 70)

# ------------------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------------------

print("\nLoading ERA5-Land training dataset...")

df = pd.read_csv(DATA_PATH, parse_dates=["date", "target_date"])

print("Original records:", len(df))

# ------------------------------------------------------------
# 2. CREATE EXPERIMENTAL FEATURES
# ------------------------------------------------------------

print("\nCreating validated experimental features...")

surface_col = "soil_moisture_0_to_7cm (m³/m³)"

df["rainfall_2day_total"] = (
    df["PRECTOTCORR"]
    + df["PRECTOTCORR"].shift(1)
)

df["surface_moisture_change_1day"] = (
    df[surface_col]
    - df[surface_col].shift(1)
)

df = df.dropna().reset_index(drop=True)

print("Records after feature preparation:", len(df))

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
    "day_of_year_cos",
    "rainfall_2day_total",
    "surface_moisture_change_1day"
]

X = df[feature_columns]
y = df["target_next_day"]

print("Number of features:", len(feature_columns))
print("Feature matrix:", X.shape)
print("Target shape:", y.shape)

if X.isnull().any().any() or y.isnull().any():
    raise ValueError("Missing values detected. Training stopped.")

# ------------------------------------------------------------
# 4. LOAD VALIDATED EXPERIMENTAL MODEL
# ------------------------------------------------------------

print("\nLoading validated spike-aware Random Forest...")

experimental_model = joblib.load(EXPERIMENTAL_MODEL_PATH)

print("Model type:", type(experimental_model).__name__)

# Confirm the feature order matches the experimental model
if list(experimental_model.feature_names_in_) != feature_columns:
    raise ValueError(
        "Feature order mismatch between experimental model "
        "and final training features."
    )

# Clone the model configuration without copying fitted trees
final_model = clone(experimental_model)

# ------------------------------------------------------------
# 5. TRAIN ON ALL AVAILABLE HISTORICAL RECORDS
# ------------------------------------------------------------

print("\nTraining final model on all available records...")

final_model.fit(X, y)

print("Final model training completed.")

# ------------------------------------------------------------
# 6. SAVE FINAL MODEL
# ------------------------------------------------------------

FINAL_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

joblib.dump(final_model, FINAL_MODEL_PATH)

print("\nFinal model saved:")
print(FINAL_MODEL_PATH)

# ------------------------------------------------------------
# 7. SAVE FEATURE IMPORTANCE
# ------------------------------------------------------------

importance_df = pd.DataFrame({
    "feature": feature_columns,
    "importance": final_model.feature_importances_
})

importance_df = importance_df.sort_values(
    by="importance",
    ascending=False
)

importance_df.to_csv(IMPORTANCE_PATH, index=False)

print("\nTop 5 important features:")
print(importance_df.head(5).to_string(index=False))

# ------------------------------------------------------------
# 8. SAVE TRAINING METADATA
# ------------------------------------------------------------

metadata = {
    "project": "CropSentry",
    "model_name": "Final Spike-Aware Random Forest",
    "model_type": "RandomForestRegressor",
    "target": "Next-day surface soil moisture (0-7 cm)",
    "target_unit": "m3/m3",
    "dataset": "ERA5-Land soil moisture + NASA POWER weather",
    "training_records": int(len(df)),
    "number_of_features": len(feature_columns),
    "features": feature_columns,
    "training_input_date_start": str(df["date"].min().date()),
    "training_input_date_end": str(df["date"].max().date()),
    "target_date_start": str(df["target_date"].min().date()),
    "target_date_end": str(df["target_date"].max().date()),
    "validation_method": "Historical expanding-window walk-forward validation",
    "walk_forward_records": 1825,
    "walk_forward_original_mae": 0.009888,
    "walk_forward_experimental_mae": 0.009038,
    "walk_forward_persistence_mae": 0.011187,
    "experimental_mae_improvement_percent": 8.60,
    "important_note": (
        "Walk-forward metrics are historical validation results. "
        "They are not training-set performance or a new independent "
        "test of this final model. ERA5-Land values are reanalysis "
        "data, not direct field sensor measurements."
    )
}

with open(METADATA_PATH, "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=4)

print("\nMetadata saved:")
print(METADATA_PATH)

# ------------------------------------------------------------
# 9. FINAL SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("FINAL ENVIRONMENTAL MODEL TRAINING COMPLETED")
print("=" * 70)

print("Training records:", len(df))
print("Features:", len(feature_columns))
print("Input date range:",
      df["date"].min().date(), "to", df["date"].max().date())

print("Target date range:",
      df["target_date"].min().date(), "to",
      df["target_date"].max().date())

print("\nSaved files:")
print("1. Final Random Forest model")
print("2. Feature importance CSV")
print("3. Training metadata JSON")

print("\nOriginal and experimental models were not overwritten.")

print("\nNOTE: No training-set accuracy is reported as test accuracy.")

print("\nCROPSENTRY FINAL MODEL READY FOR PIPELINE DEVELOPMENT")
print("=" * 70)
