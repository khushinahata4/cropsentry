
import pandas as pd
import joblib
import numpy as np
from pathlib import Path

print("=" * 65)
print("CROPSENTRY - ERA5-LAND SAVED MODEL PIPELINE TEST")
print("=" * 65)

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

project_root = Path(__file__).resolve().parents[3]

model_path = (
    project_root / "environmental_model"
    / "saved_model" / "era5land_soil_moisture_model.pkl"
)

data_path = (
    project_root / "environmental_model"
    / "preprocessing"
    / "era5land_soil_moisture_training_data.csv"
)

predictions_path = (
    project_root / "environmental_model"
    / "training"
    / "era5land_test_predictions.csv"
)

output_path = (
    project_root / "environmental_model"
    / "training"
    / "era5land_pipeline_test_result.csv"
)

# --------------------------------------------------
# 2. LOAD SAVED MODEL
# --------------------------------------------------

print("\nLoading saved model...")

model = joblib.load(model_path)

print("Saved model loaded successfully!")

# --------------------------------------------------
# 3. LOAD TRAINING DATASET
# --------------------------------------------------

print("\nLoading training dataset...")

df = pd.read_csv(
    data_path,
    parse_dates=["date", "target_date"]
)

print("Dataset loaded successfully!")
print("Total records:", len(df))

# --------------------------------------------------
# 4. IDENTIFY FEATURES
# --------------------------------------------------

soil_columns = [
    col for col in df.columns
    if "soil_moisture" in col.lower()
]

weather_columns = [
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "WS2M",
    "PRECTOTCORR"
]

seasonal_columns = [
    "day_of_year_sin",
    "day_of_year_cos"
]

if len(soil_columns) != 4:
    raise ValueError(
        f"Expected 4 soil moisture columns, found {len(soil_columns)}"
    )

for col in weather_columns + seasonal_columns:
    if col not in df.columns:
        raise ValueError(f"Missing feature: {col}")

feature_columns = (
    soil_columns
    + weather_columns
    + seasonal_columns
)

# If the saved model stores its original feature names,
# use that exact feature order.
if hasattr(model, "feature_names_in_"):
    model_features = list(model.feature_names_in_)

    if set(model_features) != set(feature_columns):
        raise ValueError(
            "Dataset features do not match saved model features.\n"
            f"Model: {model_features}\n"
            f"Dataset: {feature_columns}"
        )

    feature_columns = model_features

print("\nSelected features:")
for i, col in enumerate(feature_columns, start=1):
    print(f"{i}. {col}")

print("\nTotal features:", len(feature_columns))

# --------------------------------------------------
# 5. RECREATE TEST DATA SPLIT
# --------------------------------------------------

split_index = int(len(df) * 0.80)

test_df = df.iloc[split_index:].copy()

print("\nTest records:", len(test_df))

sample = test_df.iloc[[100]]

X_sample = sample[feature_columns]

actual_value = sample["target_next_day"].iloc[0]

sample_date = sample["target_date"].iloc[0]

# --------------------------------------------------
# 6. RUN INDEPENDENT PREDICTION
# --------------------------------------------------

print("\nRunning independent prediction...")

pipeline_prediction = float(model.predict(X_sample)[0])

print("Independent prediction generated successfully!")

# --------------------------------------------------
# 7. READ ORIGINAL TEST PREDICTIONS
# --------------------------------------------------

print("\nLoading original test predictions...")

saved_predictions = pd.read_csv(
    predictions_path,
    parse_dates=["target_date"]
)

print("\nOriginal prediction file columns:")
print(saved_predictions.columns.tolist())

if "target_date" not in saved_predictions.columns:
    raise ValueError(
        "The original predictions file has no target_date column."
    )

matching_row = saved_predictions[
    saved_predictions["target_date"] == sample_date
]

original_prediction = np.nan
prediction_column = None

if not matching_row.empty:

    # Try common prediction-column names.
    possible_names = [
        "model_prediction",
        "predicted_value",
        "predicted_soil_moisture",
        "prediction",
        "predicted",
        "rf_prediction",
        "random_forest_prediction",
        "y_pred",
        "model_pred"
    ]

    lower_columns = {
        col.lower(): col
        for col in saved_predictions.columns
    }

    for name in possible_names:
        if name in lower_columns:
            prediction_column = lower_columns[name]
            break

    # If no common name is found, search for a column
    # containing prediction-related words.
    if prediction_column is None:
        for col in saved_predictions.columns:
            name = col.lower()

            if (
                ("predict" in name or "predicted" in name)
                and pd.api.types.is_numeric_dtype(
                    saved_predictions[col]
                )
            ):
                prediction_column = col
                break

    if prediction_column is not None:
        original_prediction = float(
            matching_row[prediction_column].iloc[0]
        )

# --------------------------------------------------
# 8. DISPLAY RESULTS
# --------------------------------------------------

print("\n" + "=" * 65)
print("PREDICTION PIPELINE TEST RESULTS")
print("=" * 65)

print("Target date:", sample_date.date())

print(
    "Actual soil moisture:",
    round(actual_value, 6)
)

print(
    "Independent saved-model prediction:",
    round(pipeline_prediction, 6)
)

if not np.isnan(original_prediction):

    print("Original prediction column:", prediction_column)

    print(
        "Original training prediction:",
        round(original_prediction, 6)
    )

    difference = abs(
        pipeline_prediction - original_prediction
    )

    print("Prediction difference:", difference)

    if np.isclose(
        pipeline_prediction,
        original_prediction,
        rtol=1e-5,
        atol=1e-7
    ):
        print("\nSUCCESS: Predictions match!")
    else:
        print("\nWARNING: Predictions do not match.")

else:
    print(
        "\nOriginal prediction column could not be identified."
    )
    print(
        "The independent prediction succeeded, "
        "but comparison is not yet verified."
    )

print(
    "\nAbsolute prediction error:",
    round(abs(actual_value - pipeline_prediction), 6)
)

# --------------------------------------------------
# 9. SAVE PIPELINE TEST RESULT
# --------------------------------------------------

result = pd.DataFrame({
    "target_date": [sample_date],
    "actual_soil_moisture": [actual_value],
    "saved_model_prediction": [pipeline_prediction],
    "original_training_prediction": [original_prediction]
})

result.to_csv(output_path, index=False)

print("\nTest result saved:")
print(output_path)

print("\n" + "=" * 65)
print("PIPELINE TEST COMPLETED")
print("=" * 65)
