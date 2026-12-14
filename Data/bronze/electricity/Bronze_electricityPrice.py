
import requests
import json
import uuid
from datetime import date, timedelta, datetime, timezone

# Create a unique ID for this run
run_id = str(uuid.uuid4())

# Record when the data loading starts
load_timestamp = datetime.now(timezone.utc).isoformat()

# Source information
source_name = "Elpriset Just Nu"
file_name = "electricity_prices_SE3.json"

# Set the period for the electricity prices
start_date = date(2025, 12, 1)
end_date = date(2026, 12, 1)

# We are using electricity price area SE3 (Stockholm)
zone = "SE3"

# Store all electricity prices in one list
raw_data = []

# Track the result of the run
status = "success"
error_message = None

try:
    # Start with the first date
    current_date = start_date

    # Download electricity prices day by day
    while current_date <= end_date:

        # Build the API URL for the current date
        url = (
            f"https://www.elprisetjustnu.se/api/v1/prices/"
            f"{current_date.year}/"
            f"{current_date.strftime('%m-%d')}_{zone}.json"
        )

        # Request the electricity prices from the API
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        # Add the downloaded prices to our list
        daily_data = response.json()
        raw_data.extend(daily_data)

        print("Downloaded:", current_date)

        # Move on to the next day
        current_date += timedelta(days=1)

    # Save all collected electricity prices as a JSON file
    with open(file_name, "w", encoding="utf-8") as file:
        json.dump(raw_data, file, ensure_ascii=False, indent=4)

except Exception as error:
    status = "failed"
    error_message = str(error)

finally:
    # Create a log entry for this run
    log_entry = {
        "run_id": run_id,
        "load_timestamp": load_timestamp,
        "source_name": source_name,
        "file_name": file_name,
        "row_count": len(raw_data),
        "status": status,
        "error_message": error_message
    }

    # Load previous logs if the file already exists
    try:
        with open("electricity_load_log.json", "r", encoding="utf-8") as file:
            logs = json.load(file)
    except FileNotFoundError:
        logs = []

    # Add the new log entry
    logs.append(log_entry)

    # Save all logs
    with open("electricity_load_log.json", "w", encoding="utf-8") as file:
        json.dump(logs, file, ensure_ascii=False, indent=4)

print("\nDownload completed!")
print("Run ID:", run_id)
print("Status:", status)
print("Total records:", len(raw_data))

if status == "failed":
    raise RuntimeError(error_message)
