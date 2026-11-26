
import os
import json
import joblib
import pandas as pd
import numpy as np

print("=" * 75)
print("CROPSENTRY - ENVIRONMENTAL PIPELINE VALIDATION")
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

METADATA_PATH = (
    "environmental_model/saved_model/"
    "cropsentry_spike_classifier_metadata.json"
)

OUTPUT_PATH = (
    "environmental_model/training/"
    "cropsentry_environmental_pipeline_output.csv"
)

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

passed = 0
failed = 0


def check(name, condition):

    global passed, failed

    if condition:
        passed += 1
        print(f"[PASS] {name}")
    else:
        failed += 1
        print(f"[FAIL] {name}")


# --------------------------------------------------
# TEST 1: FILE EXISTENCE
# --------------------------------------------------

print("\nTEST 1: REQUIRED FILES")
print("-" * 75)

required_files = [
    DATA_PATH,
    REGRESSION_MODEL_PATH,
    CLASSIFIER_MODEL_PATH,
    METADATA_PATH,
    OUTPUT_PATH
]

missing_files = [
    path for path in required_files
    if not os.path.isfile(path)
]

for path in required_files:
    check(
        f"File exists: {path}",
        os.path.isfile(path)
    )

if missing_files:
    raise FileNotFoundError(
        f"Missing files: {missing_files}"
    )


# --------------------------------------------------
# TEST 2: DATASET VALIDATION
# --------------------------------------------------

print("\nTEST 2: DATASET VALIDATION")
print("-" * 75)

df = pd.read_csv(
    DATA_PATH,
    parse_dates=["date"]
)

check("Dataset is not empty", len(df) > 0)

check(
    "Date column has no missing values",
    df["date"].notna().all()
)

check(
    "No duplicate dates",
    not df["date"].duplicated().any()
)

check(
    "Dates are in chronological order",
    df["date"].is_monotonic_increasing
)

raw_features = [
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

check(
    "All required raw features exist",
    set(raw_features).issubset(df.columns)
)


# --------------------------------------------------
# TEST 3: FEATURE ENGINEERING
# --------------------------------------------------

print("\nTEST 3: FEATURE ENGINEERING")
print("-" * 75)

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

latest_features = df.iloc[-1][FEATURES].to_frame().T

check(
    "Exactly 14 features prepared",
    len(FEATURES) == 14
)

# Convert the feature matrix to numeric values.
# Invalid strings will become NaN and cause the test to fail.

numeric_features = latest_features.apply(
    pd.to_numeric,
    errors="coerce"
)

numeric_array = numeric_features.to_numpy(
    dtype=float
)

check(
    "All feature values are numeric",
    not np.isnan(numeric_array).any()
)

check(
    "No missing values in latest features",
    not numeric_features.isnull().any().any()
)

check(
    "All latest feature values are finite",
    np.isfinite(numeric_array).all()
)


# --------------------------------------------------
# TEST 4: MODEL LOADING
# --------------------------------------------------

print("\nTEST 4: MODEL LOADING")
print("-" * 75)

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

check(
    "Regression model loaded",
    regression_model is not None
)

check(
    "Spike classifier loaded",
    classifier_model is not None
)

check(
    "Metadata feature order matches",
    metadata["features"] == FEATURES
)

check(
    "Both models expect 14 features",
    regression_model.n_features_in_ == 14
    and classifier_model.n_features_in_ == 14
)


# --------------------------------------------------
# TEST 5: MODEL PREDICTIONS
# --------------------------------------------------

print("\nTEST 5: MODEL PREDICTIONS")
print("-" * 75)

regression_prediction = float(
    regression_model.predict(
        numeric_features
    )[0]
)

classifier_probabilities = (
    classifier_model.predict_proba(
        numeric_features
    )[0]
)

classes = list(classifier_model.classes_)

check(
    "Classifier contains spike class",
    1 in classes
)

spike_index = classes.index(1)

spike_probability = float(
    classifier_probabilities[spike_index]
)

check(
    "Regression prediction is finite",
    np.isfinite(regression_prediction)
)

check(
    "Regression prediction is within physical range",
    0 <= regression_prediction <= 1
)

check(
    "Spike probability is finite",
    np.isfinite(spike_probability)
)

check(
    "Spike probability is between 0 and 1",
    0 <= spike_probability <= 1
)

check(
    "Classifier probabilities sum to 1",
    np.isclose(
        classifier_probabilities.sum(),
        1.0
    )
)


# --------------------------------------------------
# TEST 6: SAVED OUTPUT VALIDATION
# --------------------------------------------------

print("\nTEST 6: SAVED OUTPUT VALIDATION")
print("-" * 75)

output = pd.read_csv(
    OUTPUT_PATH,
    parse_dates=["Input_Date", "Prediction_Date"]
)

required_output_columns = {
    "Input_Date",
    "Prediction_Date",
    "Predicted_Next_Day_Surface_Moisture",
    "Spike_Probability",
    "Experimental_Spike_Alert"
}

check(
    "Output contains exactly one prediction",
    len(output) == 1
)

check(
    "Required output columns exist",
    required_output_columns.issubset(output.columns)
)

check(
    "Output prediction date is next day",
    (
        output.iloc[0]["Prediction_Date"]
        - output.iloc[0]["Input_Date"]
    ).days == 1
)

check(
    "Saved moisture prediction is finite",
    np.isfinite(
        output.iloc[0][
            "Predicted_Next_Day_Surface_Moisture"
        ]
    )
)

check(
    "Saved spike probability is valid",
    0 <= output.iloc[0]["Spike_Probability"] <= 1
)

check(
    "Saved output agrees with regression model",
    np.isclose(
        output.iloc[0][
            "Predicted_Next_Day_Surface_Moisture"
        ],
        regression_prediction,
        atol=1e-6
    )
)

check(
    "Saved output agrees with classifier",
    np.isclose(
        output.iloc[0]["Spike_Probability"],
        spike_probability,
        atol=1e-6
    )
)


# --------------------------------------------------
# FINAL VALIDATION SUMMARY
# --------------------------------------------------

print("\n" + "=" * 75)
print("VALIDATION SUMMARY")
print("=" * 75)

print("Tests passed:", passed)
print("Tests failed:", failed)
print("Total tests:", passed + failed)

if failed == 0:
    print("\nALL ENVIRONMENTAL PIPELINE TESTS PASSED")
else:
    print("\nSOME ENVIRONMENTAL PIPELINE TESTS FAILED")

print("=" * 75)
