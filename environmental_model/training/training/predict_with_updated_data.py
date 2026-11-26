
import os
import json
import joblib
import numpy as np
import pandas as pd

from pathlib import Path

# ============================================================
# CROPSENTRY - PREDICTION USING UPDATED ENVIRONMENTAL DATA
# ============================================================

ROOT = Path(__file__).resolve().parents[3]

DATA_PATH = (
    ROOT
    / "environmental_model"
    / "preprocessing"
    / "updated_combined_era5land_environmental_data.csv"
)

MODEL_PATH = (
    ROOT
    / "environmental_model"
    / "saved_model"
    / "cropsentry_final_era5land_rf.pkl"
)

OUTPUT_PATH = (
    ROOT
    / "environmental_model"
    / "training"
    / "updated_data_prediction.csv"
)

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

FEATURE_COLUMNS = SOIL_COLUMNS + WEATHER_COLUMNS + [
    "day_of_year_sin",
    "day_of_year_cos",
    "rainfall_2day_total",
    "surface_moisture_change_1day",
]


def main():

    print("=" * 75)
    print("CROPSENTRY - UPDATED ENVIRONMENTAL DATA PREDICTION")
    print("=" * 75)

    # --------------------------------------------------------
    # 1. LOAD UPDATED DATASET
    # --------------------------------------------------------

    print("\nLoading updated environmental dataset...")

    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    data = pd.read_csv(DATA_PATH, parse_dates=["date"])
    data = data.sort_values("date").reset_index(drop=True)

    print("Total records:", len(data))
    print("First date:", data["date"].min().date())
    print("Latest date:", data["date"].max().date())

    # --------------------------------------------------------
    # 2. VALIDATE REQUIRED COLUMNS
    # --------------------------------------------------------

    required_columns = ["date"] + SOIL_COLUMNS + WEATHER_COLUMNS

    missing_columns = [
        column for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    if data[required_columns].isnull().any().any():
        raise ValueError("Dataset contains missing required values.")

    if data["date"].duplicated().any():
        raise ValueError("Duplicate dates found.")

    # --------------------------------------------------------
    # 3. LOAD FINAL TRAINED MODEL
    # --------------------------------------------------------

    print("\nLoading final trained model...")

    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

    model = joblib.load(MODEL_PATH)

    print("Model loaded successfully.")

    if hasattr(model, "n_features_in_"):
        print("Expected model features:", model.n_features_in_)

        if model.n_features_in_ != len(FEATURE_COLUMNS):
            raise ValueError(
                "Model feature count does not match the prediction pipeline."
            )

    # --------------------------------------------------------
    # 4. CREATE EXPERIMENTAL FEATURES
    # --------------------------------------------------------

    print("\nCreating 14 model features...")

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
        data[SOIL_COLUMNS[0]]
        - data[SOIL_COLUMNS[0]].shift(1)
    )

    # --------------------------------------------------------
    # 5. SELECT LATEST COMPLETE OBSERVATION
    # --------------------------------------------------------

    valid_data = data.dropna(subset=FEATURE_COLUMNS).copy()

    if valid_data.empty:
        raise ValueError("No complete records available for prediction.")

    latest = valid_data.iloc[-1]

    latest_input_date = latest["date"]
    prediction_date = latest_input_date + pd.Timedelta(days=1)

    X_latest = pd.DataFrame(
        [latest[FEATURE_COLUMNS].to_numpy(dtype=float)],
        columns=FEATURE_COLUMNS
    )

    if X_latest.isnull().any().any():
        raise ValueError("Prediction features contain missing values.")

    # --------------------------------------------------------
    # 6. GENERATE PREDICTION
    # --------------------------------------------------------

    print("\nGenerating next-day soil moisture prediction...")

    prediction = float(model.predict(X_latest)[0])

    if not 0 <= prediction <= 1:
        raise ValueError(
            f"Predicted soil moisture is outside the valid range: {prediction}"
        )

    # --------------------------------------------------------
    # 7. DISPLAY RESULTS
    # --------------------------------------------------------

    print("\n" + "=" * 75)
    print("CROPSENTRY PREDICTION RESULT")
    print("=" * 75)

    print("Latest input observation:", latest_input_date.date())
    print("Prediction date:", prediction_date.date())

    print(
        "Observed surface soil moisture:",
        round(float(latest[SOIL_COLUMNS[0]]), 6),
        "m³/m³"
    )

    print(
        "Previous rainfall:",
        round(float(data.iloc[-2]["PRECTOTCORR"]), 3),
        "mm"
    )

    print(
        "Latest rainfall:",
        round(float(latest["PRECTOTCORR"]), 3),
        "mm"
    )

    print(
        "Two-day rainfall total:",
        round(float(latest["rainfall_2day_total"]), 3),
        "mm"
    )

    print(
        "One-day moisture change:",
        round(float(latest["surface_moisture_change_1day"]), 6),
        "m³/m³"
    )

    print("-" * 75)

    print(
        "PREDICTED NEXT-DAY SURFACE SOIL MOISTURE:",
        round(prediction, 6),
        "m³/m³"
    )

    print("=" * 75)

    # --------------------------------------------------------
    # 8. SAVE PREDICTION
    # --------------------------------------------------------

    result = pd.DataFrame([{
        "input_date": latest_input_date,
        "prediction_date": prediction_date,
        "observed_surface_moisture": float(latest[SOIL_COLUMNS[0]]),
        "predicted_surface_moisture": prediction,
        "latest_rainfall_mm": float(latest["PRECTOTCORR"]),
        "rainfall_2day_total_mm": float(latest["rainfall_2day_total"]),
        "surface_moisture_change_1day": float(
            latest["surface_moisture_change_1day"]
        ),
        "data_source": "ERA5-Land reanalysis + NASA POWER daily weather",
        "model": "CropSentry final Random Forest - 14 features"
    }])

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUTPUT_PATH, index=False)

    print("\nPrediction saved successfully:")
    print(OUTPUT_PATH)

    print("\nIMPORTANT:")
    print(
        "This is a model prediction of ERA5-Land surface soil moisture, "
        "not a direct field sensor measurement."
    )
    print(
        "The prediction date is one day after the latest available "
        "historical observation. It is not a live weather forecast."
    )

    print("\nCROPSENTRY UPDATED-DATA PREDICTION COMPLETED")
    print("=" * 75)


if __name__ == "__main__":
    main()
