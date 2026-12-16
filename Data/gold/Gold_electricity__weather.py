
import pandas as pd

# Loading the electricity data from Silver
electricity = pd.read_parquet(
    "../silver/electricity/electricity_prices_SE3_silver.parquet"
)

# Loading weather data from Silver
weather = pd.read_parquet(
    "../silver/weather/weather_stockholm_silver.parquet"
)

# Display first 5 rows
print("Electricity data:")
print(electricity.head())

print("\nWeather data:")
print(weather.head())

# Display number of rows
print("\nElectricity rows:", len(electricity))
print("Weather rows:", len(weather))


# Create an hourly UTC key for electricity data
electricity["hour_utc"] = (
    electricity["timestamp_utc"].dt.floor("h")
)

# Create an hourly UTC key for weather data
weather["hour_utc"] = weather["timestamp_utc"]


# Display the new hourly keys
print("\nElectricity hourly key:")
print(electricity[["timestamp_utc", "hour_utc"]].head(8))

print("\nWeather hourly key:")
print(weather[["timestamp_utc", "hour_utc"]].head(5))


# Select relevant weather columns
weather_for_merge = weather[
    [
        "hour_utc",
        "temperature_c",
        "precipitation",
        "wind_speed_100m_ms"
    ]
].copy()


# Merge electricity and weather data
gold = pd.merge(
    electricity,
    weather_for_merge,
    on="hour_utc",
    how="left",
    validate="many_to_one"
)


# Present the merged data
print("\nGold data:")
print(gold.head(10))

# Check number of rows
print("\nGold rows:", len(gold))


# Examine missing weather values
print("\nMissing weather values:")
print(gold["temperature_c"].isna().sum())

# Examine rows with missing weather data
missing_weather = gold[gold["temperature_c"].isna()]

print("\nRows with missing weather data:")
print(missing_weather[["timestamp_utc", "hour_utc"]])

print("\nNumber of missing weather rows:", len(missing_weather))


# Gold data quality control
print("\nGold data quality:")

print("Total rows:", len(gold))

print(
    "Duplicate electricity timestamps:",
    gold["timestamp_utc"].duplicated().sum()
)

print(
    "Missing temperature values:",
    gold["temperature_c"].isna().sum()
)

print(
    "Missing precipitation values:",
    gold["precipitation"].isna().sum()
)

print(
    "Missing wind speed values:",
    gold["wind_speed_100m_ms"].isna().sum()
)


# Check metadata columns
print("\nElectricity metadata:")
print(
    gold[
        [
            "city",
            "zone",
            "source_url",
            "load_timestamp",
            "run_id"
        ]
    ].head()
)

print("\nGold columns:")
print(gold.columns.tolist())


# Save Gold data as Parquet
gold.to_parquet("electricity_weather_gold.parquet",index=False)

print("\nGold data saved successfully.")
