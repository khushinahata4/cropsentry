
import pandas as pd
import numpy as np
import joblib
import json

from pathlib import Path

from sklearn.ensemble import (
    RandomForestRegressor,
    ExtraTreesRegressor,
    GradientBoostingRegressor,
    HistGradientBoostingRegressor
)

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


# ==========================================
# 1. PROJECT PATHS
# ==========================================

PROJECT_DIR = Path(__file__).resolve().parents[2]

DATA_FILE = (
    PROJECT_DIR
    / "environmental_model"
    / "preprocessing"
    / "soil_moisture_training_data.csv"
)

MODEL_DIR = (
    PROJECT_DIR
    / "environmental_model"
    / "saved_model"
)

MODEL_DIR.mkdir(parents=True, exist_ok=True)

MODEL_FILE = MODEL_DIR / "soil_moisture_improved_model.pkl"

METRICS_FILE = MODEL_DIR / "soil_moisture_improved_metrics.json"

PREDICTIONS_FILE = MODEL_DIR / "soil_moisture_test_predictions.csv"

IMPORTANCE_FILE = MODEL_DIR / "improved_feature_importance.csv"


# ==========================================
# 2. LOAD DATASET
# ==========================================

def main():

    print("Loading soil-moisture training dataset...")

    df = pd.read_csv(DATA_FILE)

    df["date"] = pd.to_datetime(df["date"])
    df["target_date"] = pd.to_datetime(df["target_date"])

    df = df.sort_values("date").reset_index(drop=True)

    print("Dataset loaded successfully!")
    print("Original records:", len(df))


    # ======================================
    # 3. CREATE HISTORICAL FEATURES
    # ======================================

    print("\nCreating historical soil-moisture features...")

    # Previous soil-moisture observations
    for lag in [1, 2, 3, 7, 14]:

        df[f"soil_moisture_lag_{lag}"] = (
            df["soil_moisture_0_7cm"].shift(lag)
        )

    # Rolling soil-moisture averages
    for window in [3, 7, 14]:

        df[f"soil_moisture_mean_{window}d"] = (
            df["soil_moisture_0_7cm"]
            .rolling(window=window)
            .mean()
        )

    # Recent rainfall accumulation
    for window in [3, 7]:

        df[f"rainfall_sum_{window}d"] = (
            df["PRECTOTCORR"]
            .rolling(window=window)
            .sum()
        )

    # Remove rows without enough historical data
    df = df.dropna().reset_index(drop=True)

    print("Records after feature creation:", len(df))


    # ======================================
    # 4. DEFINE INPUT FEATURES AND TARGET
    # ======================================

    original_features = [
        "soil_moisture_0_7cm",
        "soil_moisture_7_28cm",
        "soil_moisture_28_100cm",
        "soil_moisture_100_255cm",
        "T2M",
        "T2M_MAX",
        "T2M_MIN",
        "RH2M",
        "WS2M",
        "PRECTOTCORR",
        "day_of_year_sin",
        "day_of_year_cos"
    ]

    historical_features = [
        f"soil_moisture_lag_{lag}"
        for lag in [1, 2, 3, 7, 14]
    ]

    rolling_features = [
        f"soil_moisture_mean_{window}d"
        for window in [3, 7, 14]
    ]

    rainfall_features = [
        f"rainfall_sum_{window}d"
        for window in [3, 7]
    ]

    feature_columns = (
        original_features
        + historical_features
        + rolling_features
        + rainfall_features
    )

    X = df[feature_columns]
    y = df["target_next_day"]


    # ======================================
    # 5. CHRONOLOGICAL DATA SPLIT
    # ======================================

    print("\nSplitting data chronologically...")

    train_end = int(len(df) * 0.70)
    validation_end = int(len(df) * 0.80)

    X_train = X.iloc[:train_end]
    y_train = y.iloc[:train_end]

    X_validation = X.iloc[train_end:validation_end]
    y_validation = y.iloc[train_end:validation_end]

    X_train_validation = X.iloc[:validation_end]
    y_train_validation = y.iloc[:validation_end]

    X_test = X.iloc[validation_end:]
    y_test = y.iloc[validation_end:]

    print("Training records:", len(X_train))
    print("Validation records:", len(X_validation))
    print("Testing records:", len(X_test))

    print(
        "Training period:",
        df["date"].iloc[0],
        "to",
        df["date"].iloc[train_end - 1]
    )

    print(
        "Validation period:",
        df["date"].iloc[train_end],
        "to",
        df["date"].iloc[validation_end - 1]
    )

    print(
        "Testing period:",
        df["date"].iloc[validation_end],
        "to",
        df["date"].iloc[-1]
    )


    # ======================================
    # 6. DEFINE MODELS
    # ======================================

    models = {

        "Random Forest": RandomForestRegressor(
            n_estimators=300,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=3,
            max_features=0.8,
            random_state=42,
            n_jobs=-1
        ),

        "Extra Trees": ExtraTreesRegressor(
            n_estimators=300,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=3,
            max_features=0.8,
            random_state=42,
            n_jobs=-1
        ),

        "Gradient Boosting": GradientBoostingRegressor(
            n_estimators=200,
            learning_rate=0.03,
            max_depth=2,
            min_samples_leaf=5,
            subsample=0.8,
            random_state=42
        ),

        "Hist Gradient Boosting": HistGradientBoostingRegressor(
            max_iter=250,
            learning_rate=0.05,
            max_leaf_nodes=15,
            l2_regularization=1.0,
            random_state=42
        )
    }


    # ======================================
    # 7. TRAIN AND COMPARE MODELS
    # ======================================

    print("\nTraining and comparing models...")

    validation_results = {}

    best_model_name = None
    best_validation_mae = float("inf")

    for name, model in models.items():

        print(f"\nTraining {name}...")

        model.fit(X_train, y_train)

        predictions = model.predict(X_validation)

        mae = mean_absolute_error(
            y_validation,
            predictions
        )

        rmse = np.sqrt(
            mean_squared_error(
                y_validation,
                predictions
            )
        )

        r2 = r2_score(
            y_validation,
            predictions
        )

        validation_results[name] = {
            "MAE": float(mae),
            "RMSE": float(rmse),
            "R2": float(r2)
        }

        print(f"Validation MAE: {mae:.6f}")
        print(f"Validation RMSE: {rmse:.6f}")
        print(f"Validation R2: {r2:.6f}")

        if mae < best_validation_mae:

            best_validation_mae = mae
            best_model_name = name


    # ======================================
    # 8. SELECT BEST VALIDATION MODEL
    # ======================================

    print("\nBest model selected:", best_model_name)

    best_model = models[best_model_name]


    # ======================================
    # 9. RETRAIN USING TRAIN + VALIDATION
    # ======================================

    print("\nRetraining selected model...")

    best_model.fit(
        X_train_validation,
        y_train_validation
    )

    print("Final model training completed!")


    # ======================================
    # 10. TEST FINAL MODEL
    # ======================================

    print("\nEvaluating final model on test data...")

    test_predictions = best_model.predict(X_test)

    mae = mean_absolute_error(
        y_test,
        test_predictions
    )

    rmse = np.sqrt(
        mean_squared_error(
            y_test,
            test_predictions
        )
    )

    r2 = r2_score(
        y_test,
        test_predictions
    )


    # ======================================
    # 11. EVALUATE PERSISTENCE BASELINE
    # ======================================

    print("\nEvaluating persistence baseline...")

    baseline_predictions = (
        X_test["soil_moisture_0_7cm"].to_numpy()
    )

    baseline_mae = mean_absolute_error(
        y_test,
        baseline_predictions
    )

    baseline_rmse = np.sqrt(
        mean_squared_error(
            y_test,
            baseline_predictions
        )
    )

    baseline_r2 = r2_score(
        y_test,
        baseline_predictions
    )


    # ======================================
    # 12. DISPLAY FINAL RESULTS
    # ======================================

    print("\n===================================")
    print("FINAL MODEL RESULTS")
    print("===================================")

    print("Selected model:", best_model_name)

    print(f"MAE:  {mae:.6f}")
    print(f"RMSE: {rmse:.6f}")
    print(f"R2:   {r2:.6f}")

    print("\nPERSISTENCE BASELINE")

    print(f"MAE:  {baseline_mae:.6f}")
    print(f"RMSE: {baseline_rmse:.6f}")
    print(f"R2:   {baseline_r2:.6f}")

    beats_baseline = mae < baseline_mae

    print("\nBeats baseline:", beats_baseline)


    # ======================================
    # 13. SAVE MODEL
    # ======================================

    model_bundle = {
        "model": best_model,
        "feature_columns": feature_columns,
        "model_name": best_model_name,
        "target": "Next-day surface soil moisture (0-7 cm)",
        "data_source": "Open-Meteo ERA5-Land reanalysis"
    }

    joblib.dump(model_bundle, MODEL_FILE)

    print("\nImproved model saved:")
    print(MODEL_FILE)


    # ======================================
    # 14. SAVE EVALUATION METRICS
    # ======================================

    metrics = {
        "selected_model": best_model_name,
        "training_records": int(len(X_train)),
        "validation_records": int(len(X_validation)),
        "testing_records": int(len(X_test)),
        "feature_count": int(len(feature_columns)),
        "features": feature_columns,
        "validation_results": validation_results,
        "test_results": {
            "MAE": float(mae),
            "RMSE": float(rmse),
            "R2": float(r2)
        },
        "persistence_baseline": {
            "MAE": float(baseline_mae),
            "RMSE": float(baseline_rmse),
            "R2": float(baseline_r2)
        },
        "beats_baseline": bool(beats_baseline)
    }

    with open(METRICS_FILE, "w") as file:

        json.dump(
            metrics,
            file,
            indent=4
        )

    print("\nEvaluation metrics saved:")
    print(METRICS_FILE)


    # ======================================
    # 15. SAVE TEST PREDICTIONS
    # ======================================

    prediction_df = pd.DataFrame({

        "date": df["date"].iloc[validation_end:].values,

        "target_date": df["target_date"].iloc[
            validation_end:
        ].values,

        "actual_soil_moisture": y_test.values,

        "predicted_soil_moisture": test_predictions,

        "baseline_prediction": baseline_predictions
    })

    prediction_df.to_csv(
        PREDICTIONS_FILE,
        index=False
    )

    print("\nTest predictions saved:")
    print(PREDICTIONS_FILE)


    # ======================================
    # 16. SAVE FEATURE IMPORTANCE
    # ======================================

    if hasattr(best_model, "feature_importances_"):

        importance_df = pd.DataFrame({

            "Feature": feature_columns,

            "Importance": best_model.feature_importances_

        })

        importance_df = importance_df.sort_values(
            by="Importance",
            ascending=False
        )

        importance_df.to_csv(
            IMPORTANCE_FILE,
            index=False
        )

        print("\nFeature importance saved:")
        print(IMPORTANCE_FILE)

        print("\nTOP 10 IMPORTANT FEATURES")

        print(
            importance_df.head(10).to_string(index=False)
        )


    # ======================================
    # 17. COMPLETION
    # ======================================

    print("\n===================================")
    print("MODEL IMPROVEMENT COMPLETED!")
    print("===================================")

    if beats_baseline:

        print("The selected model beats the baseline.")

    else:

        print("The selected model does not beat the baseline yet.")
        print("Further model improvement is required.")


# ==========================================
# 18. EXECUTE PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
