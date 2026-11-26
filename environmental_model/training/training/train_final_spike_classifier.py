
import os
import json
import joblib
import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestClassifier

print("=" * 75)
print("CROPSENTRY - FINAL SPIKE CLASSIFIER TRAINING")
print("=" * 75)

DATA_PATH = (
    "environmental_model/preprocessing/"
    "era5land_soil_moisture_training_data.csv"
)

MODEL_PATH = (
    "environmental_model/saved_model/"
    "cropsentry_spike_classifier.pkl"
)

METADATA_PATH = (
    "environmental_model/saved_model/"
    "cropsentry_spike_classifier_metadata.json"
)

SPIKE_THRESHOLD = 0.45
SPIKE_INCREASE = 0.05

surface_col = "soil_moisture_0_to_7cm (m³/m³)"

FEATURES = [
    surface_col,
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

print("\nLoading historical training data...")

df = pd.read_csv(
    DATA_PATH,
    parse_dates=["date", "target_date"]
)

df = df.sort_values("date").reset_index(drop=True)

print("Original records:", len(df))

# Feature engineering
df["day_of_year_sin"] = np.sin(
    2 * np.pi * df["date"].dt.day_of_year / 365.25
)

df["day_of_year_cos"] = np.cos(
    2 * np.pi * df["date"].dt.day_of_year / 365.25
)

df["rainfall_2day_total"] = (
    df["PRECTOTCORR"]
    + df["PRECTOTCORR"].shift(1)
)

df["surface_moisture_change_1day"] = (
    df[surface_col]
    - df[surface_col].shift(1)
)

# Create next-day spike labels
df["spike_label"] = (
    df["target_next_day"] - df[surface_col]
    >= SPIKE_INCREASE
).astype(int)

# Remove rows with unavailable features
df = df.dropna(
    subset=FEATURES + [
        "spike_label",
        "target_date"
    ]
).reset_index(drop=True)

X = df[FEATURES]
y = df["spike_label"]

print("\nDataset preparation completed.")
print("Usable records:", len(df))
print("Number of features:", len(FEATURES))
print("Normal records:", int((y == 0).sum()))
print("Spike records:", int((y == 1).sum()))

if y.nunique() < 2:
    raise ValueError(
        "Training data must contain both normal and spike records."
    )

print("\nTraining final Random Forest classifier...")

model = RandomForestClassifier(
    n_estimators=500,
    max_features="sqrt",
    min_samples_leaf=3,
    class_weight="balanced_subsample",
    random_state=42,
    n_jobs=-1
)

model.fit(X, y)

print("\nFinal classifier training completed.")

# Create output directory
os.makedirs(
    os.path.dirname(MODEL_PATH),
    exist_ok=True
)

# Save trained model
joblib.dump(model, MODEL_PATH)

print("\nSaved classifier:")
print(MODEL_PATH)

# Prepare metadata
metadata = {
    "project": "CropSentry AI",
    "model_name": "Final Random Forest Spike Classifier",
    "algorithm": "RandomForestClassifier",
    "n_estimators": 500,
    "max_features": "sqrt",
    "min_samples_leaf": 3,
    "class_weight": "balanced_subsample",
    "random_state": 42,
    "number_of_features": len(FEATURES),
    "features": FEATURES,
    "spike_definition": (
        "Next-day surface soil moisture increase "
        "greater than or equal to 0.05 m3/m3"
    ),
    "experimental_probability_threshold": SPIKE_THRESHOLD,
    "probability_calibration": "Not applied",
    "training_records": len(df),
    "normal_records": int((y == 0).sum()),
    "spike_records": int((y == 1).sum()),
    "training_start_date": str(df["date"].min().date()),
    "training_end_date": str(df["date"].max().date()),
    "target_start_date": str(df["target_date"].min().date()),
    "target_end_date": str(df["target_date"].max().date()),
    "training_note": (
        "Final model fitted on all available historical "
        "training records. Training metrics are not "
        "independent evaluation metrics."
    )
}

with open(
    METADATA_PATH,
    "w",
    encoding="utf-8"
) as file:
    json.dump(
        metadata,
        file,
        indent=4
    )

print("\nSaved metadata:")
print(METADATA_PATH)

# Display feature importance
importance_df = pd.DataFrame({
    "Feature": FEATURES,
    "Importance": model.feature_importances_
}).sort_values(
    "Importance",
    ascending=False
)

print("\nFEATURE IMPORTANCE")
print("=" * 75)

print(
    importance_df.round(5).to_string(index=False)
)

print("\nFINAL SPIKE CLASSIFIER SAVED SUCCESSFULLY")
print("=" * 75)
