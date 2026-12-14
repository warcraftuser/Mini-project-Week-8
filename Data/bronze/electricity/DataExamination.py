
import pandas as pd
import json

# Load the raw electricity data
with open("electricity_prices_SE3.json", "r", encoding="utf-8") as file:
    raw_data = json.load(file)

# Convert the data into a DataFrame
df = pd.DataFrame(raw_data)

# Convert timestamps to UTC for the examination
df["time_start"] = pd.to_datetime(df["time_start"], utc=True)
df["time_end"] = pd.to_datetime(df["time_end"], utc=True)

# Take a look at the data
print(df.head())

print("\nNumber of rows:", len(df))

print("\nColumns:")
print(df.columns.tolist())

# Check for missing values
print("\nMissing values:")
print(df.isnull().sum())

# Check for duplicate rows
print("\nDuplicate rows:", df.duplicated().sum())

# Check data types
print("\nData types:")
print(df.dtypes)

# Check the date range
print("\nFirst timestamp:", df["time_start"].min())
print("Last timestamp:", df["time_start"].max())

# Check if any dates are missing
available_dates = set(df["time_start"].dt.date)

expected_dates = set(
    pd.date_range(
        start="2025-12-01",
        end="2026-12-01",
        freq="D"
    ).date
)

missing_dates = sorted(expected_dates - available_dates)

print("\nExpected number of days:", len(expected_dates))
print("Available number of days:", len(available_dates))
print("Missing days:", len(missing_dates))
print("Missing dates:", missing_dates)
