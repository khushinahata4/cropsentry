
import os
import json
import joblib
import pandas as pd
import numpy as np

print("=" * 75)
print("CROPSENTRY - COMBINED ENVIRONMENTAL ML PIPELINE")
print("=" * 75)

# --------------------------------------------------
# FILE PATHS
# --------------------------------------------------

DATA_PATH = (
    "environmental_model/preprocessing/"
    "updated_combined_era5land_environmental_data.csv"
)

REGRESSION_MODEL_PATH = (
    "environmental_model/saved_model/"
    "cropsentry_final_era5land_rf.pkl"
)

CLASSIFIER_MODEL_PATH = (
    "environmental_model/saved_model/"
    "cropsentry_spike_classifier.pkl"
)

CLASSIFIER_METADATA_PATH = (
    "environmental_model/saved_model/"
    "cropsentry_spike_classifier_metadata.json"
)

OUTPUT_PATH = (
    "environmental_model/training/"
    "cropsentry_environmental_pipeline_output.csv"
)

SPIKE_THRESHOLD = 0.45

SURFACE_COL = "soil_moisture_0_to_7cm (m³/m³)"

FEATURES = [
    SURFACE_COL,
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

# --------------------------------------------------
# LOAD UPDATED ENVIRONMENTAL DATA
# --------------------------------------------------

print("\nLoading updated environmental dataset...")

if not os.path.exists(DATA_PATH):
    raise FileNotFoundError(DATA_PATH)

df = pd.read_csv(
    DATA_PATH,
    parse_dates=["date"]
)

df = df.sort_values("date").reset_index(drop=True)

print("Total records:", len(df))
print("Available date range:",
      df["date"].min().date(),
      "to",
      df["date"].max().date())

if len(df) < 2:
    raise ValueError(
        "At least two daily records are required."
    )

# --------------------------------------------------
# FEATURE ENGINEERING
# --------------------------------------------------

print("\nPreparing model features...")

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
    df[SURFACE_COL]
    - df[SURFACE_COL].shift(1)
)

latest = df.iloc[-1]
previous = df.iloc[-2]

latest_features = latest[FEATURES].to_frame().T

if latest_features.isnull().any().any():
    raise ValueError(
        "Latest input record contains missing features."
    )

# --------------------------------------------------
# LOAD SAVED MODELS
# --------------------------------------------------

print("\nLoading saved ML models...")

for path in [
    REGRESSION_MODEL_PATH,
    CLASSIFIER_MODEL_PATH,
    CLASSIFIER_METADATA_PATH
]:
    if not os.path.exists(path):
        raise FileNotFoundError(path)

regression_model = joblib.load(
    REGRESSION_MODEL_PATH
)

classifier_model = joblib.load(
    CLASSIFIER_MODEL_PATH
)

with open(
    CLASSIFIER_METADATA_PATH,
    "r",
    encoding="utf-8"
) as file:
    classifier_metadata = json.load(file)

if classifier_metadata["features"] != FEATURES:
    raise ValueError(
        "Classifier metadata features do not match pipeline features."
    )

print("Regression model loaded.")
print("Spike classifier loaded.")

# --------------------------------------------------
# REGRESSION PREDICTION
# --------------------------------------------------

print("\nRunning soil moisture regression...")

moisture_prediction = float(
    regression_model.predict(latest_features)[0]
)

# --------------------------------------------------
# SPIKE CLASSIFICATION
# --------------------------------------------------

print("\nRunning spike classification...")

classes = list(classifier_model.classes_)

if 1 not in classes:
    raise ValueError(
        "Classifier does not contain the spike class."
    )

spike_class_index = classes.index(1)

spike_probability = float(
    classifier_model.predict_proba(
        latest_features
    )[0, spike_class_index]
)

spike_alert = (
    spike_probability >= SPIKE_THRESHOLD
)

# --------------------------------------------------
# PREPARE COMBINED OUTPUT
# --------------------------------------------------

input_date = latest["date"]
prediction_date = input_date + pd.Timedelta(days=1)

actual_current_moisture = float(
    latest[SURFACE_COL]
)

actual_previous_moisture = float(
    previous[SURFACE_COL]
)

output = pd.DataFrame([{
    "Input_Date": input_date.date(),
    "Prediction_Date": prediction_date.date(),

    "Latest_Surface_Moisture": actual_current_moisture,

    "Previous_Surface_Moisture": actual_previous_moisture,

    "Predicted_Next_Day_Surface_Moisture":
        moisture_prediction,

    "Predicted_Moisture_Change":
        moisture_prediction - actual_current_moisture,

    "Spike_Probability": spike_probability,

    "Experimental_Spike_Threshold":
        SPIKE_THRESHOLD,

    "Experimental_Spike_Alert":
        "YES" if spike_alert else "NO",

    "Rainfall_Latest_Day_mm":
        float(latest["PRECTOTCORR"]),

    "Rainfall_Two_Day_Total_mm":
        float(latest["rainfall_2day_total"])
}])

# --------------------------------------------------
# SAVE OUTPUT
# --------------------------------------------------

os.makedirs(
    os.path.dirname(OUTPUT_PATH),
    exist_ok=True
)

output.to_csv(
    OUTPUT_PATH,
    index=False
)

# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

print("\n" + "=" * 75)
print("CROPSENTRY ENVIRONMENTAL PREDICTION RESULTS")
print("=" * 75)

print("Input date:", input_date.date())
print("Prediction date:", prediction_date.date())

print(
    "\nLatest observed surface moisture:",
    round(actual_current_moisture, 6),
    "m³/m³"
)

print(
    "Predicted next-day surface moisture:",
    round(moisture_prediction, 6),
    "m³/m³"
)

print(
    "Predicted moisture change:",
    round(
        moisture_prediction - actual_current_moisture,
        6
    ),
    "m³/m³"
)

print(
    "\nSpike probability:",
    round(spike_probability * 100, 2),
    "%"
)

print(
    "Experimental alert threshold:",
    SPIKE_THRESHOLD * 100,
    "%"
)

print(
    "Experimental spike alert:",
    "YES" if spike_alert else "NO"
)

print("\nSaved combined prediction:")
print(OUTPUT_PATH)

print("\nCOMBINED ENVIRONMENTAL PIPELINE COMPLETED")
print("=" * 75)
