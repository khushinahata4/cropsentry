
import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
    confusion_matrix
)

print("=" * 75)
print("CROPSENTRY - SPIKE CLASSIFIER WALK-FORWARD VALIDATION")
print("=" * 75)

# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------

DATA_PATH = (
    "environmental_model/preprocessing/"
    "era5land_soil_moisture_training_data.csv"
)

SPIKE_THRESHOLD = 0.45
SPIKE_INCREASE = 0.05

FEATURES = [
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

# ---------------------------------------------------------
# LOAD DATA
# ---------------------------------------------------------

print("\nLoading historical dataset...")

df = pd.read_csv(DATA_PATH, parse_dates=["date", "target_date"])
df = df.sort_values("date").reset_index(drop=True)

surface_col = "soil_moisture_0_to_7cm (m³/m³)"

# ---------------------------------------------------------
# FEATURE ENGINEERING
# ---------------------------------------------------------

print("Preparing 14 model features...")

df["day_of_year_sin"] = np.sin(
    2 * np.pi * df["date"].dt.dayofyear / 365.25
)

df["day_of_year_cos"] = np.cos(
    2 * np.pi * df["date"].dt.dayofyear / 365.25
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
    df["target_next_day"] - df[surface_col]
    >= SPIKE_INCREASE
).astype(int)

df = df.dropna(subset=FEATURES + ["spike_label"]).reset_index(drop=True)

X = df[FEATURES]
y = df["spike_label"]

print("Usable records:", len(df))
print("Total spike events:", int(y.sum()))
print("Total non-spike records:", int((y == 0).sum()))

# ---------------------------------------------------------
# WALK-FORWARD VALIDATION
# ---------------------------------------------------------

print("\nStarting five chronological validation folds...")
print("Fixed classification threshold:", SPIKE_THRESHOLD)

tscv = TimeSeriesSplit(n_splits=5, test_size=365)

all_actual = []
all_predicted = []
all_probabilities = []

fold_results = []

for fold, (train_index, test_index) in enumerate(tscv.split(X), start=1):

    X_train = X.iloc[train_index]
    X_test = X.iloc[test_index]

    y_train = y.iloc[train_index]
    y_test = y.iloc[test_index]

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

    predictions = (
        probabilities >= SPIKE_THRESHOLD
    ).astype(int)

    precision = precision_score(
        y_test, predictions, zero_division=0
    )

    recall = recall_score(
        y_test, predictions, zero_division=0
    )

    f1 = f1_score(
        y_test, predictions, zero_division=0
    )

    average_precision = (
        average_precision_score(y_test, probabilities)
        if y_test.sum() > 0 else np.nan
    )

    matrix = confusion_matrix(
        y_test, predictions, labels=[0, 1]
    )

    fold_results.append({
        "Fold": fold,
        "Start_Date": df.iloc[test_index[0]]["target_date"],
        "End_Date": df.iloc[test_index[-1]]["target_date"],
        "Records": len(test_index),
        "Actual_Spikes": int(y_test.sum()),
        "Predicted_Spikes": int(predictions.sum()),
        "Precision": precision,
        "Recall": recall,
        "F1": f1,
        "Average_Precision": average_precision
    })

    all_actual.extend(y_test.tolist())
    all_predicted.extend(predictions.tolist())
    all_probabilities.extend(probabilities.tolist())

    print("\n" + "-" * 65)
    print("FOLD", fold)
    print("-" * 65)
    print("Training records:", len(train_index))
    print("Testing records:", len(test_index))
    print("Actual spikes:", int(y_test.sum()))
    print("Predicted spikes:", int(predictions.sum()))
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"F1-score: {f1:.4f}")
    print(f"Average precision: {average_precision:.4f}")

    print("Confusion matrix:")
    print(matrix)

# ---------------------------------------------------------
# COMBINED RESULTS
# ---------------------------------------------------------

all_actual = np.array(all_actual)
all_predicted = np.array(all_predicted)
all_probabilities = np.array(all_probabilities)

print("\n" + "=" * 75)
print("COMBINED WALK-FORWARD RESULTS")
print("=" * 75)

print("Evaluation records:", len(all_actual))
print("Actual spike events:", int(all_actual.sum()))
print("Predicted spike events:", int(all_predicted.sum()))

print(
    "Precision:",
    round(precision_score(all_actual, all_predicted, zero_division=0), 4)
)

print(
    "Recall:",
    round(recall_score(all_actual, all_predicted, zero_division=0), 4)
)

print(
    "F1-score:",
    round(f1_score(all_actual, all_predicted, zero_division=0), 4)
)

print(
    "Average precision:",
    round(average_precision_score(all_actual, all_probabilities), 4)
)

print("\nCombined confusion matrix:")
print(confusion_matrix(all_actual, all_predicted, labels=[0, 1]))

# ---------------------------------------------------------
# SAVE RESULTS
# ---------------------------------------------------------

results_df = pd.DataFrame(fold_results)

output_path = (
    "environmental_model/training/"
    "spike_classifier_walk_forward_results.csv"
)

results_df.to_csv(output_path, index=False)

print("\nFOLD-WISE SUMMARY")
print(results_df.to_string(index=False))

print("\nSaved results to:")
print(output_path)

print("\nWALK-FORWARD VALIDATION COMPLETED")
print("=" * 75)
