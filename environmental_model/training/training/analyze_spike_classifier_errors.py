
import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import TimeSeriesSplit

print("=" * 75)
print("CROPSENTRY - SPIKE CLASSIFIER ERROR ANALYSIS")
print("=" * 75)

DATA_PATH = (
    "environmental_model/preprocessing/"
    "era5land_soil_moisture_training_data.csv"
)

OUTPUT_PATH = (
    "environmental_model/training/"
    "spike_classifier_error_analysis.csv"
)

THRESHOLD = 0.45
SPIKE_INCREASE = 0.05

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

df = pd.read_csv(DATA_PATH, parse_dates=["date", "target_date"])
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
    df["PRECTOTCORR"] + df["PRECTOTCORR"].shift(1)
)

df["surface_moisture_change_1day"] = (
    df[surface_col] - df[surface_col].shift(1)
)

df["spike_label"] = (
    df["target_next_day"] - df[surface_col]
    >= SPIKE_INCREASE
).astype(int)

df = df.dropna(subset=FEATURES + ["spike_label"]).reset_index(drop=True)

X = df[FEATURES]
y = df["spike_label"]

# Five chronological folds, matching previous validation
tscv = TimeSeriesSplit(n_splits=5, test_size=365)

error_records = []

print("\nReproducing five validation folds...")

for fold, (train_idx, test_idx) in enumerate(tscv.split(X), start=1):

    X_train = X.iloc[train_idx]
    X_test = X.iloc[test_idx]

    y_train = y.iloc[train_idx]
    y_test = y.iloc[test_idx]

    model = RandomForestClassifier(
        n_estimators=500,
        max_features="sqrt",
        min_samples_leaf=3,
        class_weight="balanced_subsample",
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    probabilities = model.predict_proba(X_test)[:, 1]
    predictions = (probabilities >= THRESHOLD).astype(int)

    fold_df = df.iloc[test_idx].copy()

    fold_df["fold"] = fold
    fold_df["spike_probability"] = probabilities
    fold_df["predicted_spike"] = predictions
    fold_df["actual_spike"] = y_test.to_numpy()

    # Identify errors
    fold_df["error_type"] = np.select(
        [
            (fold_df["actual_spike"] == 1) &
            (fold_df["predicted_spike"] == 0),

            (fold_df["actual_spike"] == 0) &
            (fold_df["predicted_spike"] == 1)
        ],
        [
            "MISSED_SPIKE",
            "FALSE_ALERT"
        ],
        default="CORRECT"
    )

    errors = fold_df[
        fold_df["error_type"] != "CORRECT"
    ].copy()

    error_records.append(errors)

    print(
        f"Fold {fold}: "
        f"{len(errors)} errors, "
        f"{(fold_df['error_type'] == 'MISSED_SPIKE').sum()} missed spikes, "
        f"{(fold_df['error_type'] == 'FALSE_ALERT').sum()} false alerts"
    )

# Combine errors
errors_df = pd.concat(error_records, ignore_index=True)

# Add actual moisture increase
errors_df["actual_moisture_change"] = (
    errors_df["target_next_day"] -
    errors_df[surface_col]
)

# Sort by date
errors_df = errors_df.sort_values("target_date")

# Save detailed error records
errors_df.to_csv(OUTPUT_PATH, index=False)

print("\n" + "=" * 75)
print("ERROR SUMMARY")
print("=" * 75)

print("\nError counts:")
print(errors_df["error_type"].value_counts())

# Analyze missed spikes
missed = errors_df[
    errors_df["error_type"] == "MISSED_SPIKE"
]

print("\n" + "=" * 75)
print("MISSED SPIKE ANALYSIS")
print("=" * 75)

if len(missed) > 0:

    print("Missed spike events:", len(missed))

    print("\nAverage characteristics:")

    print(
        missed[
            [
                surface_col,
                "surface_moisture_change_1day",
                "PRECTOTCORR",
                "rainfall_2day_total",
                "RH2M",
                "T2M",
                "actual_moisture_change",
                "spike_probability"
            ]
        ].mean().round(5)
    )

    print("\nMissed spike dates:")

    print(
        missed[
            [
                "target_date",
                "actual_moisture_change",
                "spike_probability",
                surface_col,
                "PRECTOTCORR",
                "rainfall_2day_total"
            ]
        ].to_string(index=False)
    )

# Analyze false alerts
false_alerts = errors_df[
    errors_df["error_type"] == "FALSE_ALERT"
]

print("\n" + "=" * 75)
print("FALSE ALERT ANALYSIS")
print("=" * 75)

if len(false_alerts) > 0:

    print("False alerts:", len(false_alerts))

    print("\nAverage characteristics:")

    print(
        false_alerts[
            [
                surface_col,
                "surface_moisture_change_1day",
                "PRECTOTCORR",
                "rainfall_2day_total",
                "RH2M",
                "T2M",
                "actual_moisture_change",
                "spike_probability"
            ]
        ].mean().round(5)
    )

    print("\nFalse alert dates:")

    print(
        false_alerts[
            [
                "target_date",
                "actual_moisture_change",
                "spike_probability",
                surface_col,
                "PRECTOTCORR",
                "rainfall_2day_total"
            ]
        ].to_string(index=False)
    )

# Year-wise error summary
print("\n" + "=" * 75)
print("YEAR-WISE ERROR SUMMARY")
print("=" * 75)

errors_df["year"] = errors_df["target_date"].dt.year

print(
    errors_df.groupby(["year", "error_type"])
    .size()
    .unstack(fill_value=0)
)

print("\nSaved detailed analysis:")
print(OUTPUT_PATH)

print("\nSPIKE CLASSIFIER ERROR ANALYSIS COMPLETED")
print("=" * 75)
