
import requests
import json

# Choose the time period for the weather data
start_date = "2025-12-01"
end_date = "2026-12-01"

# Stockholm coordinates
latitude = 59.3293
longitude = 18.0686
city = "Stockholm"

# Weather data we want to collect
hourly_variables = [
    "temperature_2m",
    "precipitation",
    "wind_speed_100m"
]

# Open-Meteo API for historical weather data
url = "https://archive-api.open-meteo.com/v1/archive"

# Set the parameters for the API request
params = {
    "latitude": latitude,
    "longitude": longitude,
    "start_date": start_date,
    "end_date": end_date,
    "hourly": ",".join(hourly_variables),
    "timezone": "UTC"
}

# Get the weather data from the API
response = requests.get(url, params=params, timeout=60)
response.raise_for_status()

# Store the response as JSON
raw_data = response.json()

# Save the downloaded data in a JSON file
with open("weather_stockholm.json", "w", encoding="utf-8") as file:
    json.dump(raw_data, file, ensure_ascii=False, indent=4)

# Print some information about the downloaded data
print("\nDownload completed!")
print("Location:", city)
print("Weather variables:", hourly_variables)
print("Total hourly records:", len(raw_data["hourly"]["time"]))
