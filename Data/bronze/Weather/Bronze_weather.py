
import requests
import json
import uuid
from datetime import datetime, timezone

# Create a unique ID for each run
run_id = str(uuid.uuid4())

# Save the time when the data loading starts
load_timestamp = datetime.now(timezone.utc).isoformat()

# Information about the data source
source_name = "Open-Meteo Archive API"
file_name = "weather_stockholm.json"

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

# Set the initial status of the run
status = "success"
error_message = None
row_count = 0

try:
    # Send a request to the API
    response = requests.get(url, params=params, timeout=60)
    response.raise_for_status()

    # Store the response as JSON
    raw_data = response.json()

    # Count the hourly records
    row_count = len(raw_data["hourly"]["time"])

    # Save the downloaded data in a JSON file
    with open(file_name, "w", encoding="utf-8") as file:
        json.dump(raw_data, file, ensure_ascii=False, indent=4)

except Exception as error:
    # Update the status if something goes wrong
    status = "failed"
    error_message = str(error)

finally:
    # Collect information about the current run
    log_entry = {
        "run_id": run_id,
        "load_timestamp": load_timestamp,
        "source_name": source_name,
        "file_name": file_name,
        "row_count": row_count,
        "status": status,
        "error_message": error_message
    }

    # Check if a log file already exists
    try:
        with open("weather_load_log.json", "r", encoding="utf-8") as file:
            logs = json.load(file)
    except FileNotFoundError:
        # Create an empty list if no log file exists
        logs = []

    # Add the current run to the log
    logs.append(log_entry)

    # Save all runs in the log file
    with open("weather_load_log.json", "w", encoding="utf-8") as file:
        json.dump(logs, file, ensure_ascii=False, indent=4)

# Print the result of the run
print("\nDownload completed!")
print("Location:", city)
print("Weather variables:", hourly_variables)
print("Run ID:", run_id)
print("Status:", status)
print("Total hourly records:", row_count)

# Show an error if the download failed
if status == "failed":
    raise RuntimeError(error_message)
