
import joblib
import pandas as pd
import numpy as np

from pathlib import Path
from datetime import timedelta

# ============================================================
# CROPSENTRY - NEXT-DAY SOIL MOISTURE PREDICTION
# ============================================================

ROOT_DIR = Path(__file__).resolve().parents[3]

DATA_PATH = (
    ROOT_DIR
    / "environmental_model"
    / "preprocessing"
    / "combined_era5land_environmental_data.csv"
)

MODEL_PATH = (
    ROOT_DIR
    / "environmental_model"
    / "saved_model"
    / "cropsentry_final_era5land_rf.pkl"
)

OUTPUT_PATH = (
    ROOT_DIR
    / "environmental_model"
    / "training"
    / "next_day_soil_moisture_prediction.csv"
)

SURFACE_COL = "soil_moisture_0_to_7cm (m³/m³)"

FEATURE_COLUMNS = [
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

print("=" * 70)
print("CROPSENTRY - NEXT-DAY SOIL MOISTURE PREDICTION")
print("=" * 70)

# ------------------------------------------------------------
# 1. LOAD ENVIRONMENTAL DATA
# ------------------------------------------------------------

print("\nLoading combined environmental dataset...")

df = pd.read_csv(DATA_PATH, parse_dates=["date"])

df = df.sort_values("date").reset_index(drop=True)

print("Records loaded:", len(df))

print(
    "Available date range:",
    df["date"].min().date(),
    "to",
    df["date"].max().date()
)

# ------------------------------------------------------------
# 2. VERIFY REQUIRED RAW DATA COLUMNS
# ------------------------------------------------------------

print("\nChecking environmental data...")

required_columns = [
    "date",
    SURFACE_COL,
    "soil_moisture_7_to_28cm (m³/m³)",
    "soil_moisture_28_to_100cm (m³/m³)",
    "soil_moisture_100_to_255cm (m³/m³)",
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "WS2M",
    "PRECTOTCORR"
]

missing_columns = [
    col for col in required_columns
    if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

if df["date"].isnull().any():
    raise ValueError("Missing dates detected.")

if df["date"].duplicated().any():
    raise ValueError("Duplicate dates found.")

if df[required_columns].isnull().any().any():
    raise ValueError("Missing environmental values detected.")

# Ensure daily observations are consecutive.
date_gaps = df["date"].diff().dropna().dt.days

if not date_gaps.eq(1).all():
    raise ValueError(
        "Date gaps detected. Consecutive daily records are required."
    )

if len(df) < 2:
    raise ValueError(
        "At least two daily records are required."
    )

# ------------------------------------------------------------
# 3. GET LATEST AVAILABLE OBSERVATIONS
# ------------------------------------------------------------

print("\nPreparing latest available environmental observations...")

latest = df.iloc[-1]
previous = df.iloc[-2]

latest_date = latest["date"]

prediction_date = latest_date + timedelta(days=1)

print("Latest input date:", latest_date.date())
print("Prediction date:", prediction_date.date())

# ------------------------------------------------------------
# 4. CALCULATE SEASONAL FEATURES
# ------------------------------------------------------------

print("\nCalculating seasonal features...")

day_of_year = latest_date.dayofyear

day_of_year_sin = np.sin(
    2 * np.pi * day_of_year / 365.25
)

day_of_year_cos = np.cos(
    2 * np.pi * day_of_year / 365.25
)

# ------------------------------------------------------------
# 5. CALCULATE EXPERIMENTAL FEATURES
# ------------------------------------------------------------

print("\nCalculating additional validated features...")

rainfall_2day_total = (
    float(latest["PRECTOTCORR"])
    + float(previous["PRECTOTCORR"])
)

surface_moisture_change = (
    float(latest[SURFACE_COL])
    - float(previous[SURFACE_COL])
)

# ------------------------------------------------------------
# 6. BUILD THE EXACT 14-FEATURE INPUT
# ------------------------------------------------------------

features = {
    "soil_moisture_0_to_7cm (m³/m³)": latest[SURFACE_COL],

    "soil_moisture_7_to_28cm (m³/m³)": (
        latest["soil_moisture_7_to_28cm (m³/m³)"]
    ),

    "soil_moisture_28_to_100cm (m³/m³)": (
        latest["soil_moisture_28_to_100cm (m³/m³)"]
    ),

    "soil_moisture_100_to_255cm (m³/m³)": (
        latest["soil_moisture_100_to_255cm (m³/m³)"]
    ),

    "T2M": latest["T2M"],
    "T2M_MAX": latest["T2M_MAX"],
    "T2M_MIN": latest["T2M_MIN"],
    "RH2M": latest["RH2M"],
    "WS2M": latest["WS2M"],
    "PRECTOTCORR": latest["PRECTOTCORR"],

    "day_of_year_sin": day_of_year_sin,
    "day_of_year_cos": day_of_year_cos,

    "rainfall_2day_total": rainfall_2day_total,
    "surface_moisture_change_1day": surface_moisture_change
}

X = pd.DataFrame(
    [features],
    columns=FEATURE_COLUMNS
)

if X.isnull().any().any():
    raise ValueError(
        "Prediction features contain missing values."
    )

print("Prediction input shape:", X.shape)

# ------------------------------------------------------------
# 7. LOAD FINAL TRAINED MODEL
# ------------------------------------------------------------

print("\nLoading final CropSentry model...")

model = joblib.load(MODEL_PATH)

print("Model type:", type(model).__name__)

# Verify exact feature order.
if list(model.feature_names_in_) != FEATURE_COLUMNS:
    raise ValueError(
        "Feature order mismatch between model and prediction input."
    )

print("All 14 model features verified.")

# ------------------------------------------------------------
# 8. GENERATE NEXT-DAY PREDICTION
# ------------------------------------------------------------

print("\nGenerating next-day prediction...")

predicted_moisture = float(
    model.predict(X)[0]
)

# ------------------------------------------------------------
# 9. CREATE PREDICTION REPORT
# ------------------------------------------------------------

result = pd.DataFrame([{
    "input_date": latest_date.date(),
    "prediction_date": prediction_date.date(),

    "predicted_surface_moisture": predicted_moisture,

    "last_observed_surface_moisture": float(
        latest[SURFACE_COL]
    ),

    "previous_day_rainfall_mm": float(
        previous["PRECTOTCORR"]
    ),

    "latest_day_rainfall_mm": float(
        latest["PRECTOTCORR"]
    ),

    "two_day_rainfall_mm": rainfall_2day_total,

    "one_day_moisture_change": surface_moisture_change,

    "data_source": "ERA5-Land reanalysis + NASA POWER"
}])

# ------------------------------------------------------------
# 10. SAVE PREDICTION REPORT
# ------------------------------------------------------------

OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

result.to_csv(
    OUTPUT_PATH,
    index=False
)

# ------------------------------------------------------------
# 11. DISPLAY FINAL RESULTS
# ------------------------------------------------------------

print("\n" + "=" * 70)
print("CROPSENTRY NEXT-DAY PREDICTION REPORT")
print("=" * 70)

print("\nINPUT INFORMATION")

print("Latest input date:", latest_date.date())

print("Prediction date:", prediction_date.date())

print(
    "Latest observed surface moisture:",
    round(float(latest[SURFACE_COL]), 5),
    "m³/m³"
)

print("\nENVIRONMENTAL INFORMATION")

print(
    "Previous-day rainfall:",
    round(float(previous["PRECTOTCORR"]), 3),
    "mm"
)

print(
    "Latest-day rainfall:",
    round(float(latest["PRECTOTCORR"]), 3),
    "mm"
)

print(
    "Two-day rainfall total:",
    round(rainfall_2day_total, 3),
    "mm"
)

print(
    "One-day moisture change:",
    round(surface_moisture_change, 5),
    "m³/m³"
)

print("\nPREDICTION")

print(
    "Predicted next-day surface soil moisture:",
    round(predicted_moisture, 5),
    "m³/m³"
)

print("\nSAVED OUTPUT")

print(OUTPUT_PATH)

print("\nDATA LIMITATION")

print(
    "This prediction uses the latest available historical observations."
)

print(
    "The current dataset ends on December 31, 2025. "
    "This is therefore a historical demonstration, not a live "
    "November 2026 forecast."
)

print(
    "The model estimates ERA5-Land surface soil moisture, "
    "not direct field sensor measurements."
)

print("\nCROPSENTRY NEXT-DAY PREDICTION COMPLETED")
print("=" * 70)
