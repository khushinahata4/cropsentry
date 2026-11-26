
import requests
import pandas as pd
import numpy as np

from pathlib import Path
from datetime import datetime, timedelta, timezone

# ============================================================
# CROPSENTRY - AUTOMATIC ENVIRONMENTAL DATA UPDATER
# ERA5-LAND SOIL MOISTURE + NASA POWER WEATHER
# ============================================================

ROOT_DIR = Path(__file__).resolve().parents[3]

# ------------------------------------------------------------
# FILE PATHS
# ------------------------------------------------------------

EXISTING_DATA_PATH = (
    ROOT_DIR
    / "environmental_model"
    / "preprocessing"
    / "combined_era5land_environmental_data.csv"
)

OUTPUT_PATH = (
    ROOT_DIR
    / "environmental_model"
    / "preprocessing"
    / "updated_combined_era5land_environmental_data.csv"
)

NEW_DATA_PATH = (
    ROOT_DIR
    / "environmental_model"
    / "preprocessing"
    / "latest_downloaded_environmental_data.csv"
)

# ------------------------------------------------------------
# LOCATION SETTINGS
# ------------------------------------------------------------

# ERA5-Land grid cell used during model development.
ERA5_LATITUDE = 13.0
ERA5_LONGITUDE = 77.600006

# NASA POWER location used in the original weather dataset.
POWER_LATITUDE = 12.97
POWER_LONGITUDE = 77.58

# ------------------------------------------------------------
# API SETTINGS
# ------------------------------------------------------------

ERA5_URL = "https://archive-api.open-meteo.com/v1/archive"

NASA_POWER_URL = (
    "https://power.larc.nasa.gov/api/temporal/daily/point"
)

ERA5_SOIL_VARIABLES = [
    "soil_moisture_0_to_7cm",
    "soil_moisture_7_to_28cm",
    "soil_moisture_28_to_100cm",
    "soil_moisture_100_to_255cm"
]

NASA_PARAMETERS = [
    "T2M",
    "T2M_MAX",
    "T2M_MIN",
    "RH2M",
    "WS2M",
    "PRECTOTCORR"
]

SOIL_COLUMN_MAPPING = {
    "soil_moisture_0_to_7cm":
        "soil_moisture_0_to_7cm (m³/m³)",

    "soil_moisture_7_to_28cm":
        "soil_moisture_7_to_28cm (m³/m³)",

    "soil_moisture_28_to_100cm":
        "soil_moisture_28_to_100cm (m³/m³)",

    "soil_moisture_100_to_255cm":
        "soil_moisture_100_to_255cm (m³/m³)"
}

FINAL_COLUMNS = [
    "date",
    "soil_moisture_0_to_7cm (m³/m³)",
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

# ------------------------------------------------------------
# HELPER FUNCTION: API REQUEST
# ------------------------------------------------------------

def download_json(url, params, source_name):

    print(f"\nRequesting data from {source_name}...")

    try:
        response = requests.get(
            url,
            params=params,
            timeout=120
        )

        response.raise_for_status()

        data = response.json()

        if data.get("error"):
            raise RuntimeError(
                data.get("reason", "Unknown API error")
            )

        print(f"{source_name} download successful.")

        return data

    except requests.RequestException as error:

        raise RuntimeError(
            f"{source_name} API request failed: {error}"
        ) from error

# ------------------------------------------------------------
# 1. LOAD EXISTING DATASET
# ------------------------------------------------------------

print("=" * 75)
print("CROPSENTRY - AUTOMATIC ENVIRONMENTAL DATA UPDATE")
print("=" * 75)

print("\nLoading existing environmental dataset...")

if not EXISTING_DATA_PATH.exists():

    raise FileNotFoundError(
        f"Existing dataset not found: {EXISTING_DATA_PATH}"
    )

existing = pd.read_csv(
    EXISTING_DATA_PATH,
    parse_dates=["date"]
)

missing_existing = [
    col for col in FINAL_COLUMNS
    if col not in existing.columns
]

if missing_existing:

    raise ValueError(
        f"Existing dataset is missing columns: {missing_existing}"
    )

existing = existing[FINAL_COLUMNS].copy()

existing = existing.sort_values("date").reset_index(drop=True)

if existing["date"].isnull().any():

    raise ValueError("Existing dataset contains missing dates.")

if existing["date"].duplicated().any():

    raise ValueError("Existing dataset contains duplicate dates.")

if existing[FINAL_COLUMNS[1:]].isnull().any().any():

    raise ValueError("Existing dataset contains missing values.")

latest_existing_date = existing["date"].max().normalize()

first_new_date = latest_existing_date + pd.Timedelta(days=1)

print("Existing records:", len(existing))

print(
    "Existing date range:",
    existing["date"].min().date(),
    "to",
    latest_existing_date.date()
)

print("First date to download:", first_new_date.date())

# ------------------------------------------------------------
# 2. SELECT A CONSERVATIVE ERA5-LAND END DATE
# ------------------------------------------------------------

# ERA5-Land historical data has an approximately five-day
# publication delay. Use six days as a conservative buffer.

today_utc = datetime.now(timezone.utc).date()

safe_end_date = today_utc - timedelta(days=6)

print("\nCurrent UTC date:", today_utc)

print("Conservative data end date:", safe_end_date)

if first_new_date.date() > safe_end_date:

    print("\nNo new complete ERA5-Land dates are expected yet.")

    print(
        "The existing dataset will not be modified."
    )

    raise SystemExit(0)

# ------------------------------------------------------------
# 3. DOWNLOAD ERA5-LAND HOURLY SOIL MOISTURE
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("DOWNLOADING ERA5-LAND SOIL MOISTURE")
print("=" * 75)

# The existing preprocessing shifted UTC timestamps by +5 hours.
# Request one additional UTC day before the first new date so
# the shifted daily aggregation has complete hourly coverage.

era5_start_date = (
    first_new_date - pd.Timedelta(days=1)
).date()

era5_params = {
    "latitude": ERA5_LATITUDE,
    "longitude": ERA5_LONGITUDE,
    "start_date": era5_start_date.isoformat(),
    "end_date": safe_end_date.isoformat(),
    "hourly": ",".join(ERA5_SOIL_VARIABLES),
    "timezone": "UTC",
    "models": "era5_land"
}

era5_data = download_json(
    ERA5_URL,
    era5_params,
    "Open-Meteo ERA5-Land"
)

if "hourly" not in era5_data:

    raise ValueError(
        "ERA5-Land response does not contain hourly data."
    )

print(
    "Returned ERA5-Land coordinates:",
    era5_data.get("latitude"),
    era5_data.get("longitude")
)

hourly_data = era5_data["hourly"]

if "time" not in hourly_data:

    raise ValueError("ERA5-Land response has no time column.")

soil_hourly = pd.DataFrame(hourly_data)

missing_soil_variables = [
    col for col in ERA5_SOIL_VARIABLES
    if col not in soil_hourly.columns
]

if missing_soil_variables:

    raise ValueError(
        f"Missing ERA5-Land variables: {missing_soil_variables}"
    )

soil_hourly["time"] = pd.to_datetime(
    soil_hourly["time"],
    utc=True
)

# Match the original daily preparation convention.
soil_hourly["time"] = (
    soil_hourly["time"].dt.tz_convert(None)
    + pd.Timedelta(hours=5)
)

soil_hourly["date"] = (
    soil_hourly["time"].dt.normalize()
)

for column in ERA5_SOIL_VARIABLES:

    soil_hourly[column] = pd.to_numeric(
        soil_hourly[column],
        errors="coerce"
    )

# ------------------------------------------------------------
# 4. CONVERT HOURLY SOIL MOISTURE TO DAILY MEANS
# ------------------------------------------------------------

print("\nConverting hourly soil moisture to daily means...")

daily_soil = soil_hourly.groupby("date")[
    ERA5_SOIL_VARIABLES
].mean()

daily_soil_counts = soil_hourly.groupby("date")[
    ERA5_SOIL_VARIABLES
].count()

# Require all 24 hourly observations for every soil layer.
complete_soil_days = (
    daily_soil_counts.eq(24).all(axis=1)
)

daily_soil = daily_soil.loc[complete_soil_days]

daily_soil = daily_soil.reset_index()

daily_soil = daily_soil.rename(
    columns=SOIL_COLUMN_MAPPING
)

daily_soil = daily_soil[
    daily_soil["date"] >= pd.Timestamp(first_new_date)
]

daily_soil = daily_soil[
    daily_soil["date"] <= pd.Timestamp(safe_end_date)
]

print("Complete daily soil records:", len(daily_soil))

# ------------------------------------------------------------
# 5. DOWNLOAD NASA POWER DAILY WEATHER
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("DOWNLOADING NASA POWER WEATHER DATA")
print("=" * 75)

power_params = {
    "parameters": ",".join(NASA_PARAMETERS),
    "community": "AG",
    "longitude": POWER_LONGITUDE,
    "latitude": POWER_LATITUDE,
    "start": first_new_date.strftime("%Y%m%d"),
    "end": safe_end_date.strftime("%Y%m%d"),
    "format": "JSON",
    "time-standard": "LST"
}

power_data = download_json(
    NASA_POWER_URL,
    power_params,
    "NASA POWER"
)

try:

    parameter_data = (
        power_data["properties"]["parameter"]
    )

except KeyError as error:

    raise ValueError(
        "NASA POWER response has an unexpected structure."
    ) from error

weather = pd.DataFrame(parameter_data)

if weather.empty:

    raise ValueError(
        "NASA POWER returned no weather records."
    )

weather.index = pd.to_datetime(
    weather.index,
    format="%Y%m%d"
)

weather.index.name = "date"

weather = weather.reset_index()

missing_weather_variables = [
    col for col in NASA_PARAMETERS
    if col not in weather.columns
]

if missing_weather_variables:

    raise ValueError(
        f"NASA POWER missing parameters: {missing_weather_variables}"
    )

for column in NASA_PARAMETERS:

    weather[column] = pd.to_numeric(
        weather[column],
        errors="coerce"
    )

    # NASA POWER missing-value convention.
    weather[column] = weather[column].replace(
        -999,
        np.nan
    )

weather = weather[
    (weather["date"] >= pd.Timestamp(first_new_date))
    & (weather["date"] <= pd.Timestamp(safe_end_date))
]

print("NASA POWER weather records:", len(weather))

# ------------------------------------------------------------
# 6. MERGE SOIL MOISTURE AND WEATHER
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("ALIGNING ENVIRONMENTAL DATA")
print("=" * 75)

new_data = pd.merge(
    daily_soil,
    weather,
    on="date",
    how="inner",
    validate="one_to_one"
)

new_data = new_data[FINAL_COLUMNS]

new_data = new_data.sort_values("date").reset_index(drop=True)

# Keep only fully complete records.
new_data = new_data.dropna(
    subset=FINAL_COLUMNS
).reset_index(drop=True)

if new_data.empty:

    raise ValueError(
        "No complete overlapping soil-moisture and weather dates "
        "were found. The original dataset has not been modified."
    )

# ------------------------------------------------------------
# 7. VERIFY NEW DATA
# ------------------------------------------------------------

print("\nChecking downloaded records...")

if new_data["date"].duplicated().any():

    raise ValueError("Duplicate dates in downloaded data.")

new_date_gaps = (
    new_data["date"].diff().dropna().dt.days
)

if not new_date_gaps.eq(1).all():

    raise ValueError(
        "Date gaps detected in the new downloaded data. "
        "The update has been stopped to avoid silently "
        "creating an incomplete dataset."
    )

if new_data[FINAL_COLUMNS[1:]].isnull().any().any():

    raise ValueError(
        "Missing values found in downloaded environmental data."
    )

if new_data["date"].min() <= latest_existing_date:

    raise ValueError(
        "Downloaded records overlap the existing dataset."
    )

print("New complete records:", len(new_data))

print(
    "New date range:",
    new_data["date"].min().date(),
    "to",
    new_data["date"].max().date()
)

# ------------------------------------------------------------
# 8. SAVE NEWLY DOWNLOADED DATA SEPARATELY
# ------------------------------------------------------------

NEW_DATA_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

new_data.to_csv(
    NEW_DATA_PATH,
    index=False,
    date_format="%Y-%m-%d"
)

print("\nNew environmental data saved:")
print(NEW_DATA_PATH)

# ------------------------------------------------------------
# 9. APPEND NEW DATA TO EXISTING DATASET
# ------------------------------------------------------------

print("\nCombining existing and new environmental records...")

updated = pd.concat(
    [existing, new_data],
    ignore_index=True
)

updated = updated.sort_values(
    "date"
).reset_index(drop=True)

if updated["date"].duplicated().any():

    raise ValueError(
        "Duplicate dates detected after merging."
    )

# Final chronological integrity check.
all_gaps = (
    updated["date"].diff().dropna().dt.days
)

if not all_gaps.eq(1).all():

    raise ValueError(
        "The combined dataset contains date gaps. "
        "The updated dataset was not saved."
    )

if updated[FINAL_COLUMNS[1:]].isnull().any().any():

    raise ValueError(
        "Missing values detected in combined dataset."
    )

# ------------------------------------------------------------
# 10. SAVE UPDATED DATASET
# ------------------------------------------------------------

updated.to_csv(
    OUTPUT_PATH,
    index=False,
    date_format="%Y-%m-%d"
)

# ------------------------------------------------------------
# 11. DISPLAY FINAL SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("CROPSENTRY ENVIRONMENTAL DATA UPDATE COMPLETED")
print("=" * 75)

print("\nEXISTING DATA")
print("Original records:", len(existing))

print("\nNEW DATA")
print("New records downloaded:", len(new_data))

print("\nUPDATED DATASET")
print("Total records:", len(updated))

print(
    "Updated date range:",
    updated["date"].min().date(),
    "to",
    updated["date"].max().date()
)

print("\nLATEST 5 UPDATED RECORDS")

print(
    updated.tail(5).round(5).to_string(index=False)
)

print("\nSAVED FILES")

print("1. New downloaded data:")
print(NEW_DATA_PATH)

print("\n2. Updated combined dataset:")
print(OUTPUT_PATH)

print("\nORIGINAL DATASET PRESERVED:")
print(EXISTING_DATA_PATH)

print("\nIMPORTANT:")
print(
    "The updated dataset combines ERA5-Land reanalysis "
    "soil moisture with NASA POWER daily weather data."
)

print(
    "The new records have not been used to retrain the model."
)

print(
    "The original trained model and historical dataset "
    "remain unchanged."
)

print("\nCROPSENTRY DATA UPDATE SUCCESSFUL")
print("=" * 75)
