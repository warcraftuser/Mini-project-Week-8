


import pandas as pd

import json

# Load the raw weather data
with open("weather_stockholm.json", "r", encoding="utf-8") as file:
    raw_data = json.load(file)

# Convert hourly weather data into a DataFrame
df = pd.DataFrame(raw_data["hourly"])

# Add the city name
df["city"] = "Stockholm"

# Convert time to UTC for examination
df["time"] = pd.to_datetime(df["time"], utc=True)

# Check the columns
print("\nColumns:")
print(df.columns.tolist())

# Check data types
print("\nData types:")
print(df.dtypes)

# Check missing values
print("\nMissing values:")
print(df.isnull().sum())

# Check duplicate rows
print("\nDuplicate rows:")
print(df.duplicated().sum())

# Check the date range
print("\nFirst timestamp:", df["time"].min())
print("Last timestamp:", df["time"].max())

# Check total rows
print("\nTotal rows:", len(df))

# Check unique timestamps
print("Unique timestamps:", df["time"].nunique())
