

import pandas as pd

#Loading The electricity data from silver
electricity = pd.read_parquet(
    "../silver/electricity/electricity_prices_SE3_silver.parquet"
)

#Loading Weather data from Silver
weather = pd.read_parquet(
    "../silver/weather/weather_stockholm_silver.parquet"
)

# first 5 rows
print("Electricity data:")
print(electricity.head())

print(weather.head())

#The number of rows in electricity
print("Electricity rows:", len(electricity))

#Showing the number of rows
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


#Merging the data of electricprices & Weather data
# Merge electricity and weather data

# Select relevant weather columns
weather_for_merge = weather[
    [
        "hour_utc",
        "temperature_c",
        "precipitation",
        "wind_speed_100m_ms",
        "city"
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


# Presenting the merged data
print("Gold data:")
print(gold.head(10))

# Checking the number of rows
print("Gold rows:", len(gold))

# Examining missing weather values
print("Missing weather values:")
print(gold["temperature_c"].isna().sum())



# Examining rows with missing weather data
missing_weather = gold[gold["temperature_c"].isna()]

print("\nRows with missing weather data:")
print(missing_weather[["timestamp_utc", "hour_utc"]])

print("\nNumber of missing weather rows:", len(missing_weather))



#Gold data quality control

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


# Save Gold data as Parquet
gold.to_parquet(
    "electricity_weather_gold.parquet",
    index=False
)

