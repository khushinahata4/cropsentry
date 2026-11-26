
import os
import pandas as pd

# ============================================================
# CROPSENTRY - ERA5-LAND DATASET VERIFICATION
# ============================================================

file_path = os.path.join(
    "datasets",
    "environmental",
    "open-meteo-13.00N77.60E927m.csv"
)

print("=" * 65)
print("VERIFYING NEW ERA5-LAND DATASET")
print("=" * 65)

# STEP 1: Check whether the file exists
if not os.path.exists(file_path):
    print("\nERROR: Dataset file not found!")
    print("Expected location:", os.path.abspath(file_path))
    raise SystemExit

print("\nDataset found successfully!")
print("File location:", os.path.abspath(file_path))

# STEP 2: Read CSV metadata
print("\n" + "=" * 65)
print("CSV METADATA")
print("=" * 65)

with open(file_path, "r", encoding="utf-8-sig") as file:
    metadata = [
        file.readline().strip(),
        file.readline().strip()
    ]

for line in metadata:
    print(line)

# STEP 3: Load the dataset
print("\n" + "=" * 65)
print("LOADING DATASET")
print("=" * 65)

df = pd.read_csv(file_path, skiprows=2)

print("Dataset loaded successfully!")
print("Total rows:", len(df))
print("Total columns:", len(df.columns))

# STEP 4: Display column names
print("\nCOLUMN NAMES:")
for column in df.columns:
    print("-", column)

# STEP 5: Check required soil moisture columns
print("\n" + "=" * 65)
print("SOIL MOISTURE COLUMN CHECK")
print("=" * 65)

soil_columns = [
    "soil_moisture_0_to_7cm (m³/m³)",
    "soil_moisture_7_to_28cm (m³/m³)",
    "soil_moisture_28_to_100cm (m³/m³)",
    "soil_moisture_100_to_255cm (m³/m³)"
]

for column in soil_columns:
    if column in df.columns:
        print("FOUND:", column)
    else:
        print("NOT FOUND:", column)

# STEP 6: Check date information
print("\n" + "=" * 65)
print("DATE RANGE")
print("=" * 65)

if "time" in df.columns:
    df["time"] = pd.to_datetime(df["time"], errors="coerce")

    print("Start date:", df["time"].min())
    print("End date:", df["time"].max())
    print("Invalid dates:", df["time"].isna().sum())
else:
    print("ERROR: 'time' column not found!")

# STEP 7: Check coordinates and timezone
print("\n" + "=" * 65)
print("LOCATION AND TIMEZONE METADATA")
print("=" * 65)

for line in metadata:
    for item in line.split(","):
        print(item.strip())

# STEP 8: Check missing values
print("\n" + "=" * 65)
print("MISSING VALUE CHECK")
print("=" * 65)

print(df.isnull().sum().to_string())

# STEP 9: Check duplicate timestamps
print("\n" + "=" * 65)
print("DUPLICATE DATE CHECK")
print("=" * 65)

if "time" in df.columns:
    print("Duplicate timestamps:", df["time"].duplicated().sum())

# STEP 10: Soil moisture statistics
print("\n" + "=" * 65)
print("SOIL MOISTURE STATISTICS")
print("=" * 65)

available_soil_columns = [
    column for column in soil_columns
    if column in df.columns
]

if available_soil_columns:
    print(
        df[available_soil_columns]
        .describe()
        .round(4)
        .to_string()
    )
else:
    print("No expected soil moisture columns found.")

# STEP 11: Final verification summary
print("\n" + "=" * 65)
print("VERIFICATION SUMMARY")
print("=" * 65)

print("File exists: YES")
print("Rows:", len(df))
print("Columns:", len(df.columns))
print("Soil moisture variables found:",
      len(available_soil_columns), "/ 4")

if "time" in df.columns:
    print("Valid timestamps:", df["time"].notna().sum())

print("\nDATASET VERIFICATION FINISHED!")
print("=" * 65)
