
import pandas as pd
import json

# Load the raw weather data from Bronze
with open("../../bronze/Weather/weather_stockholm.json", "r", encoding="utf-8") as file:
    raw_data = json.load(file)

# Create a DataFrame from the hourly weather data
df = pd.DataFrame(raw_data["hourly"])

# Create a copy so Bronze stays unchanged
df_silver = df.copy()

# Add location and source metadata
df_silver["city"] = "Stockholm"
df_silver["zone"] = "SE3"
df_silver["source_url"] = "https://api.open-meteo.com/v1/forecast"
df_silver["load_timestamp"] = pd.Timestamp.now(tz="UTC")
df_silver["run_id"] = "silver_" + pd.Timestamp.now(tz="UTC").strftime("%Y%m%d_%H%M%S")

# Convert the time column to UTC datetime
df_silver["time"] = pd.to_datetime(
    df_silver["time"], errors="coerce", utc=True
)

# Convert weather columns to numeric values
numeric_columns = [
    "temperature_2m",
    "precipitation",
    "wind_speed_100m"
]

for column in numeric_columns:
    df_silver[column] = pd.to_numeric(
        df_silver[column], errors="coerce"
    )

# Rename columns
df_silver = df_silver.rename(columns={
    "time": "timestamp_utc",
    "temperature_2m": "temperature_c",
    "wind_speed_100m": "wind_speed_100m_ms"
})

# Update weather column names
weather_columns = [
    "temperature_c",
    "precipitation",
    "wind_speed_100m_ms"
]

# Create a column for rejection reasons
reasons = pd.Series("", index=df_silver.index)


def add_reason(mask, reason):
    reasons.loc[mask] = reasons.loc[mask].apply(
        lambda current: f"{current}; {reason}" if current else reason
    )


# Check for invalid timestamps
add_reason(
    df_silver["timestamp_utc"].isna(),
    "Invalid timestamp"
)

# Check for missing weather values
add_reason(
    df_silver[weather_columns].isna().any(axis=1),
    "Missing or invalid weather value"
)

# Check for duplicate timestamps
duplicates = df_silver.duplicated(
    subset=["timestamp_utc"], keep="first"
)

add_reason(duplicates, "Duplicate timestamp")

# Check for negative precipitation
add_reason(
    df_silver["precipitation"] < 0,
    "Negative precipitation"
)

# Check for negative wind speed
add_reason(
    df_silver["wind_speed_100m_ms"] < 0,
    "Negative wind speed"
)

# Separate accepted and rejected rows
df_silver["reject_reason"] = reasons

rejected = df_silver[df_silver["reject_reason"] != ""].copy()
silver = df_silver[df_silver["reject_reason"] == ""].copy()

# Remove rejection reason from accepted data
silver = silver.drop(columns=["reject_reason"])

# Count accepted rows before night filtering
accepted_before_filtering = len(silver)

# Convert UTC timestamps to Swedish local time
# Europe/Stockholm automatically handles summer and winter time
silver["timestamp_local"] = (
    silver["timestamp_utc"].dt.tz_convert("Europe/Stockholm")
)

# Filter data between December 1, 2025 and November 30, 2026
silver = silver[
    silver["timestamp_local"].between(
        "2025-12-01 22:00:00",
        "2026-12-01 06:00:00"
    )
].copy()

# Extract local hour
local_hour = silver["timestamp_local"].dt.hour

# Keep only data between 22:00 and 06:00 inclusive
night_mask = (
    (local_hour >= 22)
    | (local_hour < 6)
)

silver = silver[night_mask].copy()

print("\nRows after night filtering:", len(silver))

# Save Silver data
silver.to_parquet("weather_stockholm_silver.parquet", index=False)

# Save rejected rows for review
rejected.to_csv("weather_stockholm_rejected.csv", index=False)

# Create validation summary
summary = {
    "original_rows": len(df_silver),
    "accepted_rows_before_night_filter": accepted_before_filtering,
    "night_rows": len(silver),
    "rejected_rows": len(rejected),
    "missing_or_invalid_weather_values": int(
        df_silver[weather_columns].isna().any(axis=1).sum()
    ),
    "invalid_timestamps": int(
        df_silver["timestamp_utc"].isna().sum()
    ),
    "duplicate_rows": int(duplicates.sum()),
    "negative_precipitation": int(
        (df_silver["precipitation"] < 0).sum()
    ),
    "negative_wind_speed": int(
        (df_silver["wind_speed_100m_ms"] < 0).sum()
    )
}

# Save validation summary
with open("weather_validation_summary.json", "w", encoding="utf-8") as file:
    json.dump(summary, file, indent=4)

# Print validation results
print("\nSilver validation results")
print("Original rows:", len(df_silver))
print("Accepted before night filtering:", accepted_before_filtering)
print("Rows after night filtering:", len(silver))
print("Rejected rows:", len(rejected))

print("\nValidation summary:")
print(summary)

# Check the updated column names
print("\nUpdated column names:")
print(silver.columns.tolist())

# Check retained local hours
print("\nUnique local hours:")
print(sorted(silver["timestamp_local"].dt.hour.unique()))

# Check metadata columns
print("\nMetadata columns:")
print(silver[["city", "zone", "source_url", "load_timestamp", "run_id"]].head()
)




print(df_silver["wind_speed_100m_ms"].describe())