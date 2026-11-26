
import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import TimeSeriesSplit
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
    brier_score_loss,
    log_loss
)

print("=" * 75)
print("CROPSENTRY - SPIKE CLASSIFIER PROBABILITY CALIBRATION")
print("=" * 75)

DATA_PATH = (
    "environmental_model/preprocessing/"
    "era5land_soil_moisture_training_data.csv"
)

PREDICTIONS_PATH = (
    "environmental_model/training/"
    "spike_probability_calibration_predictions.csv"
)

METRICS_PATH = (
    "environmental_model/training/"
    "spike_probability_calibration_metrics.csv"
)

THRESHOLD = 0.45

surface_col = "soil_moisture_0_to_7cm (m³/m³)"

FEATURES = [
    surface_col,
    "soil_moisture_7_to_28cm (m³/m³)",
    "soil_moisture_28_to_100cm (m³/m³)",
    "soil_moisture_100_to_255cm (m³/m³)",
    "T2M", "T2M_MAX", "T2M_MIN",
    "RH2M", "WS2M", "PRECTOTCORR",
    "day_of_year_sin", "day_of_year_cos",
    "rainfall_2day_total",
    "surface_moisture_change_1day"
]


def calculate_metrics(actual, probabilities):

    predictions = (
        probabilities >= THRESHOLD
    ).astype(int)

    return {
        "Records": len(actual),
        "Actual_Spikes": int(actual.sum()),
        "Predicted_Spikes": int(predictions.sum()),

        "Precision": precision_score(
            actual, predictions, zero_division=0
        ),

        "Recall": recall_score(
            actual, predictions, zero_division=0
        ),

        "F1": f1_score(
            actual, predictions, zero_division=0
        ),

        "Average_Precision": average_precision_score(
            actual, probabilities
        ),

        "Brier_Score": brier_score_loss(
            actual, probabilities
        ),

        "Log_Loss": log_loss(
            actual,
            probabilities,
            labels=[0, 1]
        )
    }


print("\nLoading historical data...")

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
    df["PRECTOTCORR"] +
    df["PRECTOTCORR"].shift(1)
)

df["surface_moisture_change_1day"] = (
    df[surface_col] -
    df[surface_col].shift(1)
)

# Spike = next-day increase of at least 0.05
df["spike_label"] = (
    df["target_next_day"] - df[surface_col] >= 0.05
).astype(int)

df = df.dropna(
    subset=FEATURES + [
        "spike_label",
        "target_date"
    ]
).reset_index(drop=True)

X = df[FEATURES]
y = df["spike_label"]

print("Usable records:", len(df))
print("Total spike events:", int(y.sum()))

# Five chronological test folds
tscv = TimeSeriesSplit(
    n_splits=5,
    test_size=365
)

all_results = []
all_actual = []
all_raw_probabilities = []
all_calibrated_probabilities = []

print("\nStarting chronological calibration experiment...")

for fold, (train_idx, test_idx) in enumerate(
    tscv.split(X), start=1
):

    print("\n" + "-" * 75)
    print(f"FOLD {fold}")
    print("-" * 75)

    # Reserve the latest 20% of training history
    # exclusively for probability calibration.
    calibration_size = max(
        1,
        int(len(train_idx) * 0.20)
    )

    model_train_idx = train_idx[:-calibration_size]
    calibration_idx = train_idx[-calibration_size:]

    X_train = X.iloc[model_train_idx]
    y_train = y.iloc[model_train_idx]

    X_calibration = X.iloc[calibration_idx]
    y_calibration = y.iloc[calibration_idx]

    X_test = X.iloc[test_idx]
    y_test = y.iloc[test_idx].to_numpy()

    print("Model training records:", len(X_train))
    print("Calibration records:", len(X_calibration))
    print("Testing records:", len(X_test))

    if y_train.nunique() < 2:
        raise ValueError(
            f"Fold {fold}: model training data contains only one class."
        )

    if y_calibration.nunique() < 2:
        raise ValueError(
            f"Fold {fold}: calibration data contains only one class. "
            "Cannot fit probability calibration reliably."
        )

    # Train Random Forest using earlier historical data
    model = RandomForestClassifier(
        n_estimators=500,
        max_features="sqrt",
        min_samples_leaf=3,
        class_weight="balanced_subsample",
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    # Obtain probabilities on the later calibration period
    calibration_probabilities = model.predict_proba(
        X_calibration
    )[:, 1]

    # Fit Platt scaling using calibration data only
    calibrator = LogisticRegression(
        max_iter=1000,
        random_state=42
    )

    calibrator.fit(
        calibration_probabilities.reshape(-1, 1),
        y_calibration
    )

    # Predict on the untouched chronological test fold
    raw_probabilities = model.predict_proba(
        X_test
    )[:, 1]

    calibrated_probabilities = calibrator.predict_proba(
        raw_probabilities.reshape(-1, 1)
    )[:, 1]

    # Keep probabilities safely inside (0, 1)
    calibrated_probabilities = np.clip(
        calibrated_probabilities,
        1e-6,
        1 - 1e-6
    )

    target_dates = df.iloc[test_idx][
        "target_date"
    ].to_numpy()

    fold_results = pd.DataFrame({
        "Fold": fold,
        "target_date": target_dates,
        "Actual_Spike": y_test,
        "Raw_Probability": raw_probabilities,
        "Calibrated_Probability": calibrated_probabilities
    })

    all_results.append(fold_results)

    all_actual.extend(y_test)
    all_raw_probabilities.extend(raw_probabilities)
    all_calibrated_probabilities.extend(
        calibrated_probabilities
    )

    print(
        "Actual spikes in test fold:",
        int(y_test.sum())
    )

    print(
        "Raw probability range:",
        round(float(raw_probabilities.min()), 4),
        "to",
        round(float(raw_probabilities.max()), 4)
    )

    print(
        "Calibrated probability range:",
        round(float(calibrated_probabilities.min()), 4),
        "to",
        round(float(calibrated_probabilities.max()), 4)
    )

# Combine all out-of-fold predictions
predictions_df = pd.concat(
    all_results,
    ignore_index=True
)

all_actual = np.array(all_actual)
all_raw_probabilities = np.array(
    all_raw_probabilities
)
all_calibrated_probabilities = np.array(
    all_calibrated_probabilities
)

# Calculate metrics for each fold and overall
metrics_results = []

for fold in sorted(predictions_df["Fold"].unique()):

    fold_data = predictions_df[
        predictions_df["Fold"] == fold
    ]

    actual = fold_data["Actual_Spike"].to_numpy()

    raw = fold_data["Raw_Probability"].to_numpy()

    calibrated = fold_data[
        "Calibrated_Probability"
    ].to_numpy()

    raw_metrics = calculate_metrics(
        actual, raw
    )

    calibrated_metrics = calculate_metrics(
        actual, calibrated
    )

    metrics_results.append({
        "Fold": int(fold),
        "Probability_Type": "Raw",
        **raw_metrics
    })

    metrics_results.append({
        "Fold": int(fold),
        "Probability_Type": "Calibrated",
        **calibrated_metrics
    })

# Overall metrics
metrics_results.append({
    "Fold": "Overall",
    "Probability_Type": "Raw",
    **calculate_metrics(
        all_actual,
        all_raw_probabilities
    )
})

metrics_results.append({
    "Fold": "Overall",
    "Probability_Type": "Calibrated",
    **calculate_metrics(
        all_actual,
        all_calibrated_probabilities
    )
})

metrics_df = pd.DataFrame(metrics_results)

print("\n" + "=" * 75)
print("RAW VS CALIBRATED PROBABILITY RESULTS")
print("=" * 75)

print(
    metrics_df.round(4).to_string(index=False)
)

# Save prediction-level results
predictions_df.to_csv(
    PREDICTIONS_PATH,
    index=False
)

# Save evaluation metrics
metrics_df.to_csv(
    METRICS_PATH,
    index=False
)

print("\nSaved prediction results:")
print(PREDICTIONS_PATH)

print("\nSaved evaluation metrics:")
print(METRICS_PATH)

print("\nPROBABILITY CALIBRATION ANALYSIS COMPLETED")
print("=" * 75)
