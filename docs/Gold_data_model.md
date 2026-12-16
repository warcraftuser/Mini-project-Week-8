# Gold Data Model

## 1. Overview

In the Gold layer, we have brought together our electricity price data and weather data in a structured way that makes it easier to analyse.

Our project covers three cities: Stockholm, Malmö and Sundsvall.

We have created a data model with two fact tables and three shared dimension tables. This structure makes it easier to analyse the data and use it in Power BI.

## 2. Fact Tables

Our Gold layer contains two fact tables.

### FactElectricity

FactElectricity contains electricity prices from Stockholm, Malmö and Sundsvall.

Each row represents one electricity price interval of 15 minutes for a specific city.

### FactWeather

FactWeather contains hourly weather data from all three cities.

Each row represents one hourly weather observation for a specific city. The table includes measurements such as temperature, precipitation and wind speed.

## 3. Fact Table Grain

The grain describes what each row in a fact table represents.

FactElectricity: One row for each 15-minute electricity price interval and city.

FactWeather: One row for each hourly weather observation and city.

We have kept the original level of detail in both tables. This means that electricity prices remain at 15-minute intervals, while weather data remains hourly.

## 4. Dimension Tables

Our data model contains three shared dimension tables.

### DimDate

DimDate contains date information such as year, month, quarter and weekday. It allows us to analyse and compare data across different dates and periods.

### DimTime

DimTime contains time information such as hour and minute. It is useful when analysing electricity prices at 15-minute intervals and comparing them with hourly weather data.

### DimZone

DimZone contains information about the three cities: Stockholm, Malmö and Sundsvall. It allows us to compare electricity prices and weather conditions between different locations.

## 5. Data Integration

We have combined electricity price data and weather data from all three cities in our Gold layer.

The fact tables are connected through the shared dimensions DimDate, DimTime and DimZone.

Since electricity prices are recorded every 15 minutes and weather data every hour, one hourly weather observation can be linked to several electricity price intervals.

We use UTC timestamps when matching the datasets to avoid problems caused by daylight saving time.

## 6. Aggregation

We have kept the original data without aggregating it in the Gold layer.

Electricity prices remain at 15-minute intervals, while weather measurements remain hourly.

This allows us to keep the original level of detail and calculate hourly or daily averages in Power BI when needed.

## 7. Keys and Relationships

We use keys to connect the fact tables to the shared dimensions.

DimDate --> provides the date key.
DimTime --> provides the time key.
DimZone --> provides the Zone key.

Both fact tables use these keys to connect to the dimensions. This allows us to analyse electricity prices and weather data using the same dates, times and locations.

## 8. Final Data Model

Our final Gold model consists of two fact tables and three shared dimension tables.

Fact tables: FactElectricity, FactWeather

Dimension tables: DimDate, DimTime, DimZone

Both fact tables share the same dimensions. This structure is called a fact constellation schema.

The model gives us a clear way to analyse electricity prices and weather conditions across Stockholm, Malmö and Sundsvall, using different dates and times in Power BI.