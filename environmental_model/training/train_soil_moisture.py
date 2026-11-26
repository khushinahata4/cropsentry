
import pandas as pd
import numpy as np
import joblib
import json

from pathlib import Path

from sklearn.ensemble import RandomForestRegressor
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

MODEL_FILE = MODEL_DIR / "soil_moisture_model.pkl"

METRICS_FILE = MODEL_DIR / "soil_moisture_metrics.json"


# ==========================================
# 2. LOAD TRAINING DATASET
# ==========================================

def main():

    print("Loading soil-moisture training dataset...")

    df = pd.read_csv(DATA_FILE)

    print("Dataset loaded successfully!")
    print("Total records:", len(df))


    # ======================================
    # 3. DEFINE FEATURES AND TARGET
    # ======================================

    print("\nPreparing input features and target...")

    feature_columns = [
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

    X = df[feature_columns]

    y = df["target_next_day"]


    # ======================================
    # 4. CHRONOLOGICAL TRAIN-TEST SPLIT
    # ======================================

    print("\nSplitting dataset chronologically...")

    split_index = int(len(df) * 0.80)

    X_train = X.iloc[:split_index]
    X_test = X.iloc[split_index:]

    y_train = y.iloc[:split_index]
    y_test = y.iloc[split_index:]

    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))

    print(
        "Training date range:",
        df["date"].iloc[0],
        "to",
        df["date"].iloc[split_index - 1]
    )

    print(
        "Testing date range:",
        df["date"].iloc[split_index],
        "to",
        df["date"].iloc[-1]
    )


    # ======================================
    # 5. TRAIN RANDOM FOREST MODEL
    # ======================================

    print("\nTraining Random Forest Regression model...")

    model = RandomForestRegressor(
        n_estimators=300,
        max_depth=15,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    print("Model training completed!")


    # ======================================
    # 6. MAKE PREDICTIONS
    # ======================================

    print("\nPredicting next-day soil moisture...")

    y_pred = model.predict(X_test)


    # ======================================
    # 7. EVALUATE MODEL
    # ======================================

    print("\nEvaluating model performance...")

    mae = mean_absolute_error(y_test, y_pred)

    mse = mean_squared_error(y_test, y_pred)

    rmse = np.sqrt(mse)

    r2 = r2_score(y_test, y_pred)

    print("\nRANDOM FOREST RESULTS")

    print("------------------------------")

    print(f"MAE:  {mae:.6f}")

    print(f"RMSE: {rmse:.6f}")

    print(f"R2 Score: {r2:.6f}")


    # ======================================
    # 8. PERSISTENCE BASELINE
    # ======================================

    print("\nEvaluating persistence baseline...")

    # Baseline assumes tomorrow's soil moisture
    # will be equal to today's soil moisture.

    baseline_pred = X_test["soil_moisture_0_7cm"].to_numpy()

    baseline_mae = mean_absolute_error(
        y_test,
        baseline_pred
    )

    baseline_rmse = np.sqrt(
        mean_squared_error(y_test, baseline_pred)
    )

    baseline_r2 = r2_score(
        y_test,
        baseline_pred
    )

    print("\nBASELINE RESULTS")

    print("------------------------------")

    print(f"Baseline MAE:  {baseline_mae:.6f}")

    print(f"Baseline RMSE: {baseline_rmse:.6f}")

    print(f"Baseline R2:   {baseline_r2:.6f}")


    # ======================================
    # 9. SAVE EVALUATION METRICS
    # ======================================

    metrics = {
        "model": "Random Forest Regressor",
        "target": "Next-day surface soil moisture (0-7 cm)",
        "training_records": int(len(X_train)),
        "testing_records": int(len(X_test)),
        "features": feature_columns,
        "random_forest": {
            "MAE": float(mae),
            "RMSE": float(rmse),
            "R2": float(r2)
        },
        "persistence_baseline": {
            "MAE": float(baseline_mae),
            "RMSE": float(baseline_rmse),
            "R2": float(baseline_r2)
        }
    }

    with open(METRICS_FILE, "w") as file:
        json.dump(metrics, file, indent=4)

    print("\nEvaluation metrics saved!")


    # ======================================
    # 10. SAVE TRAINED MODEL
    # ======================================

    print("\nSaving trained model...")

    joblib.dump(model, MODEL_FILE)

    print("Model saved successfully!")

    print("Model location:", MODEL_FILE)


    # ======================================
    # 11. FEATURE IMPORTANCE
    # ======================================

    print("\nFEATURE IMPORTANCE")

    importance_df = pd.DataFrame({
        "Feature": feature_columns,
        "Importance": model.feature_importances_
    })

    importance_df = importance_df.sort_values(
        by="Importance",
        ascending=False
    )

    print(importance_df.to_string(index=False))

    importance_df.to_csv(
        MODEL_DIR / "feature_importance.csv",
        index=False
    )

    print("\nFeature importance saved!")

    print("\nSOIL MOISTURE MODEL TRAINING COMPLETED!")


# ==========================================
# 12. EXECUTE PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
