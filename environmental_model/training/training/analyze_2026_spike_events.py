
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error

# ============================================================
# CROPSENTRY - 2026 SOIL MOISTURE SPIKE EVENT ANALYSIS
# ============================================================

ROOT = Path(__file__).resolve().parents[3]

INPUT_PATH = (
    ROOT / "environmental_model" / "training"
    / "era5land_2026_model_evaluation.csv"
)

OUTPUT_PATH = (
    ROOT / "environmental_model" / "training"
    / "era5land_2026_spike_event_analysis.csv"
)

SPIKE_THRESHOLD = 0.05

SURFACE_COLUMN = "soil_moisture_0_to_7cm (m³/m³)"


def main():

    print("=" * 75)
    print("CROPSENTRY - 2026 SPIKE EVENT INVESTIGATION")
    print("=" * 75)

    # --------------------------------------------------------
    # 1. LOAD EVALUATION RESULTS
    # --------------------------------------------------------

    print("\nLoading 2026 evaluation results...")

    if not INPUT_PATH.exists():
        raise FileNotFoundError(INPUT_PATH)

    data = pd.read_csv(
        INPUT_PATH,
        parse_dates=["date", "target_date"]
    )

    print("Total evaluation records:", len(data))

    # --------------------------------------------------------
    # 2. IDENTIFY SPIKE EVENTS
    # --------------------------------------------------------

    data["actual_moisture_change"] = (
        data["actual_next_day"] - data[SURFACE_COLUMN]
    )

    spikes = data[
        data["actual_moisture_change"] >= SPIKE_THRESHOLD
    ].copy()

    if spikes.empty:
        print("\nNo spike events found.")
        return

    # --------------------------------------------------------
    # 3. CALCULATE EVENT ERRORS
    # --------------------------------------------------------

    spikes["model_error"] = (
        spikes["actual_next_day"] - spikes["model_prediction"]
    )

    spikes["baseline_error"] = (
        spikes["actual_next_day"]
        - spikes["persistence_prediction"]
    )

    spikes["model_absolute_error"] = spikes["model_error"].abs()

    spikes["baseline_absolute_error"] = (
        spikes["baseline_error"].abs()
    )

    spikes["predicted_moisture_change"] = (
        spikes["model_prediction"] - spikes[SURFACE_COLUMN]
    )

    spikes["spike_increase_underestimated"] = (
        spikes["actual_moisture_change"]
        - spikes["predicted_moisture_change"]
    )

    spikes["model_better_than_baseline"] = (
        spikes["model_absolute_error"]
        < spikes["baseline_absolute_error"]
    )

    spikes["prediction_direction"] = np.where(
        spikes["model_error"] > 0,
        "Underprediction",
        np.where(
            spikes["model_error"] < 0,
            "Overprediction",
            "Exact"
        )
    )

    # --------------------------------------------------------
    # 4. DISPLAY EVENT DETAILS
    # --------------------------------------------------------

    display_columns = [
        "target_date",
        SURFACE_COLUMN,
        "actual_next_day",
        "model_prediction",
        "actual_moisture_change",
        "predicted_moisture_change",
        "PRECTOTCORR",
        "rainfall_2day_total",
        "model_absolute_error",
        "prediction_direction",
        "model_better_than_baseline",
    ]

    print("\nALL 2026 SPIKE EVENTS")
    print("-" * 75)

    print(
        spikes[display_columns]
        .sort_values("target_date")
        .round(5)
        .to_string(index=False)
    )

    # --------------------------------------------------------
    # 5. SPIKE EVENT SUMMARY
    # --------------------------------------------------------

    print("\nSPIKE EVENT SUMMARY")
    print("-" * 75)

    print("Total spike events:", len(spikes))

    print(
        "Model MAE:",
        round(spikes["model_absolute_error"].mean(), 6)
    )

    print(
        "Baseline MAE:",
        round(spikes["baseline_absolute_error"].mean(), 6)
    )

    improvement = (
        (
            spikes["baseline_absolute_error"].mean()
            - spikes["model_absolute_error"].mean()
        )
        / spikes["baseline_absolute_error"].mean()
    ) * 100

    print(f"MAE improvement over baseline: {improvement:.2f}%")

    print(
        "Events where model performed better:",
        int(spikes["model_better_than_baseline"].sum())
    )

    print(
        "Underpredicted actual next-day moisture:",
        int((spikes["model_error"] > 0).sum())
    )

    print(
        "Overpredicted actual next-day moisture:",
        int((spikes["model_error"] < 0).sum())
    )

    print(
        "Mean actual spike increase:",
        round(spikes["actual_moisture_change"].mean(), 6)
    )

    print(
        "Mean predicted increase:",
        round(spikes["predicted_moisture_change"].mean(), 6)
    )

    # --------------------------------------------------------
    # 6. LARGEST MODEL ERRORS
    # --------------------------------------------------------

    print("\nFIVE LARGEST SPIKE PREDICTION ERRORS")
    print("-" * 75)

    worst = spikes.nlargest(5, "model_absolute_error")

    print(
        worst[display_columns]
        .round(5)
        .to_string(index=False)
    )

    # --------------------------------------------------------
    # 7. RAINFALL COMPARISON
    # --------------------------------------------------------

    print("\nRAINFALL ON SPIKE EVENTS")
    print("-" * 75)

    print(
        "Average same-day rainfall:",
        round(spikes["PRECTOTCORR"].mean(), 3),
        "mm"
    )

    print(
        "Average two-day rainfall:",
        round(spikes["rainfall_2day_total"].mean(), 3),
        "mm"
    )

    print(
        "Spike events with zero same-day rainfall:",
        int((spikes["PRECTOTCORR"] == 0).sum())
    )

    # --------------------------------------------------------
    # 8. SAVE RESULTS
    # --------------------------------------------------------

    spikes.to_csv(OUTPUT_PATH, index=False)

    print("\nSaved spike event analysis:")
    print(OUTPUT_PATH)

    print("\nIMPORTANT:")
    print(
        "Rainfall associations do not establish physical causation."
    )

    print(
        "This analysis evaluates predictions against ERA5-Land "
        "reanalysis observations, not field sensor measurements."
    )

    print("\n2026 SPIKE INVESTIGATION COMPLETED")
    print("=" * 75)


if __name__ == "__main__":
    main()
