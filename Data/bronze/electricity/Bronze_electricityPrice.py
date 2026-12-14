
import requests
import json
from datetime import date, timedelta

# Set the period for the electricity prices
start_date = date(2025, 12, 1)
end_date = date(2026, 12, 1)

# We are using electricity price area SE3 (Stockholm)
zone = "SE3"

# Store all electricity prices in one list
raw_data = []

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
with open("electricity_prices_SE3.json", "w", encoding="utf-8") as file:
    json.dump(raw_data, file, ensure_ascii=False, indent=4)

# Print the total number of downloaded records
print("\nDownload completed!")
print("Total records:", len(raw_data))
