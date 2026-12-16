
import pandas as pd
import json

# Load the raw electricity data from Bronze
with open("../../bronze/electricity/electricity_prices_SE3.json", "r", encoding="utf-8") as file:
    raw_data = json.load(file)

# Create a DataFrame
df = pd.DataFrame(raw_data)
print("Bronze columns:", df.columns.tolist())
#  Copy so Bronze stays unchanged
df_silver = df.copy()

# Add location and source metadata
df_silver["city"] = "Stockholm"
df_silver["zone"] = "SE3"
df_silver["source_url"] = "https://www.elprisetjustnu.se/"
df_silver["load_timestamp"] = pd.Timestamp.now(tz="UTC")
df_silver["run_id"] = "silver_" + pd.Timestamp.now(tz="UTC").strftime("%Y%m%d_%H%M%S")

# Convert price and exchange rate columns to numeric values
numeric_columns = [
    "SEK_per_kWh",
    "EUR_per_kWh",
    "EXR"
]

for column in numeric_columns:
    df_silver[column] = pd.to_numeric(
        df_silver[column], errors="coerce"
    )

# Convert timestamps to UTC
df_silver["time_start"] = pd.to_datetime(
    df_silver["time_start"], errors="coerce", utc=True
)

df_silver["time_end"] = pd.to_datetime(
    df_silver["time_end"], errors="coerce", utc=True
)

# Rename columns
df_silver = df_silver.rename(columns={
    "SEK_per_kWh": "price_sek_kwh",
    "EUR_per_kWh": "price_eur_kwh",
    "EXR": "exchange_rate",
    "time_start": "timestamp_utc",
    "time_end": "end_timestamp_utc"
})

# Update numeric column names
numeric_columns = [
    "price_sek_kwh",
    "price_eur_kwh",
    "exchange_rate"
]

# Create a column for rejection reasons
reasons = pd.Series("", index=df_silver.index)

def add_reason(mask, reason):
    reasons.loc[mask] = reasons.loc[mask].apply(
        lambda current: f"{current}; {reason}" if current else reason
    )

# Check for invalid timestamps
add_reason(
    df_silver["timestamp_utc"].isna()
    | df_silver["end_timestamp_utc"].isna(),
    "Invalid timestamp"
)

# Check that the end time is after the start time
invalid_interval = (
    df_silver["timestamp_utc"].notna()
    & df_silver["end_timestamp_utc"].notna()
    & (df_silver["end_timestamp_utc"] <= df_silver["timestamp_utc"])
)

add_reason(invalid_interval, "Invalid time interval")

# Check that each interval is 15 minutes
invalid_duration = (
    df_silver["timestamp_utc"].notna()
    & df_silver["end_timestamp_utc"].notna()
    & (
        df_silver["end_timestamp_utc"]
        - df_silver["timestamp_utc"]
        != pd.Timedelta(minutes=15)
    )
)

add_reason(invalid_duration, "Invalid interval duration")

# Check for missing or invalid numeric values
add_reason(
    df_silver[numeric_columns].isna().any(axis=1),
    "Missing or invalid numeric value"
)

# Check for duplicate timestamps
duplicates = df_silver.duplicated(
    subset=["timestamp_utc"], keep="first"
)

add_reason(duplicates, "Duplicate timestamp")

# Separate accepted and rejected rows
df_silver["reject_reason"] = reasons

rejected = df_silver[df_silver["reject_reason"] != ""].copy()
silver = df_silver[df_silver["reject_reason"] == ""].copy()

# Remove rejection reason from accepted data
silver = silver.drop(columns=["reject_reason"])

# Convert UTC timestamps to Swedish local time
silver["timestamp_local"] = (
    silver["timestamp_utc"].dt.tz_convert("Europe/Stockholm")
)

# Filter data from December 1, 2025 to November 30, 2026
silver = silver[
    silver["timestamp_local"].between(
        "2025-12-01 22:00:00",
        "2026-11-30 23:59:59"
    )
].copy()

# Extract local hour and minute
local_hour = silver["timestamp_local"].dt.hour
local_minute = silver["timestamp_local"].dt.minute

# Keep data between 22:00 and 06:00 inclusive
night_mask = (
    (local_hour >= 22)
    | (local_hour < 6)
    | ((local_hour == 6) & (local_minute == 0))
)

silver = silver[night_mask].copy()

print("\nRows after night filtering:", len(silver))
print("Local timestamp column:", silver["timestamp_local"].head())
print("Unique local hours:", sorted(silver["timestamp_local"].dt.hour.unique()))

# Save Silver data
silver.to_parquet("electricity_prices_SE3_silver.parquet", index=False)

# Save rejected rows for review
rejected.to_csv("electricity_prices_SE3_rejected.csv", index=False)

# Create validation summary
summary = {
    "original_rows": len(df_silver),
    "accepted_rows": len(silver),
    "rejected_rows": len(rejected),
    "missing_or_invalid_numeric_values": int(
        df_silver[numeric_columns].isna().any(axis=1).sum()
    ),
    "invalid_timestamps": int(
        (df_silver["timestamp_utc"].isna()
         | df_silver["end_timestamp_utc"].isna()).sum()
    ),
    "invalid_intervals": int(invalid_interval.sum()),
    "invalid_interval_duration": int(invalid_duration.sum()),
    "duplicate_rows": int(duplicates.sum())
}

# Save validation summary
with open("electricity_validation_summary.json", "w", encoding="utf-8") as file:
    json.dump(summary, file, indent=4)

# Print validation results
print("\nSilver validation results")
print("Original rows:", len(df_silver))
print("Accepted rows:", len(silver))
print("Rejected rows:", len(rejected))
print("Total rows:", len(silver) + len(rejected))

print("\nValidation summary:")
print(summary)

# Check the updated column names
print("\nUpdated column names:")
print(silver.columns.tolist())



print("\nMetadata columns:")
print(silver[["city", "zone", "source_url", "load_timestamp", "run_id"]].head())