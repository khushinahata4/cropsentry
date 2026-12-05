
"""
CropSentry Environmental Prediction Module

Purpose:
1. Predict next-day surface soil moisture.
2. Estimate probability of a soil-moisture spike.
3. Generate an experimental spike alert.
4. Provide reusable predictions for application integration.

Models:
- Random Forest Regression
- Random Forest Spike Classification
"""

from pathlib import Path
import json
from functools import lru_cache
import joblib
import numpy as np
import pandas as pd


# ==================================================
# PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = (
    BASE_DIR
    / "preprocessing"
    / "updated_combined_era5land_environmental_data.csv"
)

MODEL_DIR = BASE_DIR / "saved_model"

REGRESSION_MODEL_PATH = (
    MODEL_DIR / "cropsentry_final_era5land_rf.pkl"
)

CLASSIFIER_MODEL_PATH = (
    MODEL_DIR / "cropsentry_spike_classifier.pkl"
)

METADATA_PATH = (
    MODEL_DIR / "cropsentry_spike_classifier_metadata.json"
)


# ==================================================
# FEATURE CONFIGURATION
# ==================================================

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


# ==================================================
# LOAD TRAINED MODELS
# ==================================================

@lru_cache(maxsize=1)
def load_environmental_models():

    required_files = [
        REGRESSION_MODEL_PATH,
        CLASSIFIER_MODEL_PATH,
        METADATA_PATH
    ]

    for file_path in required_files:

        if not file_path.is_file():
            raise FileNotFoundError(
                f"Required model file not found: {file_path}"
            )

    regression_model = joblib.load(
        REGRESSION_MODEL_PATH
    )

    classifier_model = joblib.load(
        CLASSIFIER_MODEL_PATH
    )

    with open(
        METADATA_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        metadata = json.load(file)

    if metadata.get("features") != FEATURES:
        raise ValueError(
            "Classifier metadata feature order does not match."
        )

    if regression_model.n_features_in_ != len(FEATURES):
        raise ValueError(
            "Regression model feature count mismatch."
        )

    if classifier_model.n_features_in_ != len(FEATURES):
        raise ValueError(
            "Classifier model feature count mismatch."
        )

    if 1 not in list(classifier_model.classes_):
        raise ValueError(
            "Spike classifier does not contain positive class 1."
        )

    threshold = float(
        metadata.get("experimental_probability_threshold", 0.45)
    )

    if not 0 <= threshold <= 1:
        raise ValueError(
            "Invalid spike classification threshold."
        )

    return (
        regression_model,
        classifier_model,
        threshold
    )


# ==================================================
# FEATURE ENGINEERING
# ==================================================

def prepare_environmental_features(data):

    data = data.copy()

    if "date" not in data.columns:
        raise ValueError("Dataset must contain a date column.")

    data["date"] = pd.to_datetime(
        data["date"],
        errors="coerce"
    )

    data = data.sort_values("date").reset_index(drop=True)

    if data["date"].isna().any():
        raise ValueError("Dataset contains invalid dates.")

    if data["date"].duplicated().any():
        raise ValueError("Dataset contains duplicate dates.")

    required_columns = [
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
        column
        for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing environmental columns: {missing_columns}"
        )

    # Convert raw features to numeric values.

    for column in required_columns:

        data[column] = pd.to_numeric(
            data[column],
            errors="coerce"
        )

    # Seasonal features.

    day_of_year = data["date"].dt.day_of_year

    data["day_of_year_sin"] = np.sin(
        2 * np.pi * day_of_year / 365.25
    )

    data["day_of_year_cos"] = np.cos(
        2 * np.pi * day_of_year / 365.25
    )

    # Two-day rainfall total.

    data["rainfall_2day_total"] = (
        data["PRECTOTCORR"]
        + data["PRECTOTCORR"].shift(1)
    )

    # One-day surface moisture change.

    data["surface_moisture_change_1day"] = (
        data[SURFACE_COL]
        - data[SURFACE_COL].shift(1)
    )

    return data


# ==================================================
# GENERATE ENVIRONMENTAL PREDICTION
# ==================================================

def predict_environmental_conditions(data=None):

    """
    Predict environmental conditions for the day
    following the latest available input observation.

    Parameters:
        data: Optional pandas DataFrame containing
              environmental observations.

    Returns:
        Dictionary containing prediction results.
    """

    # Load dataset if no DataFrame is provided.

    if data is None:

        if not DATA_PATH.is_file():
            raise FileNotFoundError(
                f"Environmental dataset not found: {DATA_PATH}"
            )

        data = pd.read_csv(
            DATA_PATH,
            parse_dates=["date"]
        )

    if not isinstance(data, pd.DataFrame):
        raise TypeError(
            "Input data must be a pandas DataFrame."
        )

    if len(data) < 2:
        raise ValueError(
            "At least two consecutive observations are required."
        )

    # Prepare features.

    prepared_data = prepare_environmental_features(data)

    latest_row = prepared_data.iloc[-1]

    feature_values = latest_row[FEATURES]

    # Validate feature values.

    numeric_features = pd.to_numeric(
        feature_values,
        errors="coerce"
    )

    feature_array = numeric_features.to_numpy(
        dtype=float
    )

    if not np.isfinite(feature_array).all():
        raise ValueError(
            "Latest environmental features contain missing "
            "or invalid values."
        )

    model_input = pd.DataFrame(
        [feature_array],
        columns=FEATURES
    )

    # Load trained models.

    (
        regression_model,
        classifier_model,
        threshold
    ) = load_environmental_models()

    # Regression prediction.

    predicted_moisture = float(
        regression_model.predict(
            model_input
        )[0]
    )

    # Spike classification.

    probabilities = classifier_model.predict_proba(
        model_input
    )[0]

    classes = list(classifier_model.classes_)

    spike_index = classes.index(1)

    spike_probability = float(
        probabilities[spike_index]
    )

    # Current observed moisture.

    current_moisture = float(
        latest_row[SURFACE_COL]
    )

    # Predicted moisture change.

    predicted_change = (
        predicted_moisture - current_moisture
    )

    # Experimental spike alert.

    spike_alert = (
        spike_probability >= threshold
    )

    input_date = latest_row["date"]

    prediction_date = (
        input_date + pd.Timedelta(days=1)
    )

    # Return structured results.

    result = {

        "input_date": input_date.strftime("%Y-%m-%d"),

        "prediction_date": prediction_date.strftime(
            "%Y-%m-%d"
        ),

        "observed_surface_moisture": round(
            current_moisture, 6
        ),

        "predicted_surface_moisture": round(
            predicted_moisture, 6
        ),

        "predicted_moisture_change": round(
            predicted_change, 6
        ),

        "spike_probability": round(
            spike_probability, 6
        ),

        "spike_probability_percent": round(
            spike_probability * 100, 2
        ),

        "experimental_alert_threshold": threshold,

        "experimental_spike_alert": bool(
            spike_alert
        ),

        "data_source": "ERA5-Land reanalysis",

        "status": "success"

    }

    return result


# ==================================================
# OPTIONAL DIRECT EXECUTION
# ==================================================

if __name__ == "__main__":

    print("=" * 65)
    print("CROPSENTRY ENVIRONMENTAL PREDICTION MODULE")
    print("=" * 65)

    try:

        result = predict_environmental_conditions()

        print("\nPREDICTION RESULTS")
        print("-" * 65)

        for key, value in result.items():

            print(f"{key}: {value}")

        print("\nENVIRONMENTAL PREDICTION COMPLETED")

    except Exception as error:

        print("\nPREDICTION FAILED")
        print("Error:", error)

    print("=" * 65)
