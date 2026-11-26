
import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score
)

print("=" * 75)
print("CROPSENTRY - YEARLY SPIKE THRESHOLD STABILITY ANALYSIS")
print("=" * 75)

DATA_PATH = (
    "environmental_model/preprocessing/"
    "era5land_soil_moisture_training_data.csv"
)

OUTPUT_PATH = (
    "environmental_model/training/"
    "spike_threshold_yearly_comparison.csv"
)

THRESHOLDS = [0.35, 0.45]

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

# Five chronological folds
tscv = TimeSeriesSplit(
    n_splits=5,
    test_size=365
)

all_actual = []
all_probabilities = []
all_target_dates = []

print("\nTraining five chronological models...")

for fold, (train_idx, test_idx) in enumerate(
    tscv.split(X), start=1
):

    model = RandomForestClassifier(
        n_estimators=500,
        max_features="sqrt",
        min_samples_leaf=3,
        class_weight="balanced_subsample",
        random_state=42,
        n_jobs=-1
    )

    model.fit(
        X.iloc[train_idx],
        y.iloc[train_idx]
    )

    probabilities = model.predict_proba(
        X.iloc[test_idx]
    )[:, 1]

    actual = y.iloc[test_idx].to_numpy()

    dates = df.iloc[test_idx][
        "target_date"
    ].to_numpy()

    all_actual.extend(actual)
    all_probabilities.extend(probabilities)
    all_target_dates.extend(dates)

    print(
        f"Fold {fold}: "
        f"{len(test_idx)} records, "
        f"{int(actual.sum())} actual spikes"
    )

all_actual = np.array(all_actual)
all_probabilities = np.array(all_probabilities)

all_target_dates = pd.to_datetime(
    all_target_dates
)

# Combine out-of-fold predictions
# and group by actual target calendar year.
prediction_df = pd.DataFrame({
    "target_date": all_target_dates,
    "actual": all_actual,
    "probability": all_probabilities
})

prediction_df["Year"] = (
    prediction_df["target_date"].dt.year
)

results = []

print("\n" + "=" * 75)
print("YEAR-WISE THRESHOLD COMPARISON")
print("=" * 75)

for year in sorted(prediction_df["Year"].unique()):

    yearly_data = prediction_df[
        prediction_df["Year"] == year
    ]

    actual = yearly_data["actual"].to_numpy()
    probabilities = yearly_data[
        "probability"
    ].to_numpy()

    for threshold in THRESHOLDS:

        predictions = (
            probabilities >= threshold
        ).astype(int)

        tp = int(
            ((actual == 1) & (predictions == 1)).sum()
        )

        fp = int(
            ((actual == 0) & (predictions == 1)).sum()
        )

        fn = int(
            ((actual == 1) & (predictions == 0)).sum()
        )

        tn = int(
            ((actual == 0) & (predictions == 0)).sum()
        )

        precision = precision_score(
            actual,
            predictions,
            zero_division=0
        )

        recall = recall_score(
            actual,
            predictions,
            zero_division=0
        )

        f1 = f1_score(
            actual,
            predictions,
            zero_division=0
        )

        results.append({
            "Year": year,
            "Threshold": threshold,
            "Records": len(actual),
            "Actual_Spikes": int(actual.sum()),
            "Predicted_Spikes": int(predictions.sum()),
            "Precision": precision,
            "Recall": recall,
            "F1": f1,
            "True_Positives": tp,
            "False_Positives": fp,
            "Missed_Spikes": fn,
            "True_Negatives": tn
        })

results_df = pd.DataFrame(results)

print(
    results_df.round(4).to_string(index=False)
)

# Save results
results_df.to_csv(
    OUTPUT_PATH,
    index=False
)

print("\nSaved yearly comparison:")
print(OUTPUT_PATH)

print("\nYEARLY THRESHOLD STABILITY ANALYSIS COMPLETED")
print("=" * 75)
