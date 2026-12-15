# Gold Data Model

## 1. Gold Table Grain

Our Gold table contains one row for each electricity price recorded every 15 minutes.

We also include weather data from Stockholm in the same table. Since weather data is recorded once every hour, the same weather information is linked to four electricity price records.

To connect the two datasets, we created a common column called "hour_utc". This allows us to match electricity prices with the correct hourly weather observation.

We did not calculate any averages or aggregate the data because we wanted to keep the original 15 minute electricity price data, it will give us more detailed information. The original 15-minute electricity price records are kept in the Gold table.

By keeping the original data, we don´t lose any detail.


## 2. Gold Table Columns

Our Gold table contains the following columns:

| COLUMN | ---> |Description|
price_sek_kwh ---> Electricity price in SEK per kWh
price_eur_kwh ---> Electricity price in EUR per kWh
exhange_rate --> Exchange rate used for electricity price

timestamp_utc --> start time of the electricity price intervall in UTC 

end_timestamp_utc --> End time of the electricity price interval in UTC.

timestamp_local --> Local Swedish time for the electricity price interval.

hour_utc ---> Common hourly key used to join electricity and weather data.

temperature_c -->Temperature in Stockholm in degrees Celsius.

precipitation-->Amount of precipitation in Stockholm.

wind_speed_100m_ms --->Wind speed at 100 metres, measured in metres per second.

city --->City where the weather data was collected (Stockholm).


# DATA INTEGRATION
## 3. Data Integration

We combined the electricity and weather datasets using a left join in Pandas.

The electricity data was used as the main dataset because it contains more detailed information, with one record every 15 minutes.

We created a common key called "hour_utc" to match each electricity price with the corresponding hourly weather observation.

We used a left join to keep all electricity price records and add the matching weather information.

After the merge, the Gold table contained 12,020 rows. We also checked for missing weather values and found none.

## 4. Aggregation and Data Granularity

We decided not to aggregate the data in the Gold layer.

Electricity prices are recorded every 15 minutes, while weather data is recorded every hour. We wanted to keep the original electricity price intervals instead of calculating hourly averages.

This gives us more detailed data and allows us to analyse price changes during the night.

If needed, we can calculate hourly or daily averages later in Power BI without losing the original data.