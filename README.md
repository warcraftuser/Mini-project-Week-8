# Weather & Electricity Price Analytics

A data engineering group project exploring the relationship between weather and electricity spot prices in Sweden, with a practical application to overnight electric van charging.

## Business problem

A Swedish delivery company wants to reduce its overnight charging costs. Vans return at 22:00 and must be ready by 06:00. Each van requires four consecutive hours of charging at 10 kW, consuming 40 kWh per night.

The baseline strategy starts charging at 22:00. The optimized strategy selects the cheapest consecutive four-hour window within the available overnight period.

## Scope

| Zone | Representative weather location | Team member |
| --- | --- | --- |
| SE2 | Sundsvall | Bashar |
| SE3 | Stockholm | Khaled |
| SE4 | Malmö | Henrik |

Charging nights start from 1 December 2025 through 30 November 2026, inclusive. The final night ends on 1 December 2026. Timestamps are standardized to UTC for integration and converted to `Europe/Stockholm` for charging windows, including daylight saving time.

<p align="center">
  <img src="docs/images/electricity_zones.webp" alt="Swedish electricity pricing areas SE1–SE4" width="360">
</p>

*Swedish electricity pricing areas. This project covers SE2, SE3 and SE4. Weather observations represent the selected cities, not entire zones. Map supplied with the project; original attribution has not been verified.*

## Analytical questions

1. How do electricity prices vary across seasons?
2. How do electricity prices differ between the selected Swedish price zones?
3. How much could the company save by choosing the cheapest four-hour charging window instead of always starting at 22:00?
4. How do charging costs and potential savings differ between colder and milder nights, and between windy and calm nights?
5. Can historical prices and weather data support electricity price prediction? (Optional extension.)

## Data sources

| Source | Data | Resolution |
| --- | --- | --- |
| [Elpriset just nu API](https://www.elprisetjustnu.se/elpris-api) | Electricity spot prices in SEK/kWh and EUR/kWh, exchange rates | 15 minutes |
| [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api) | Temperature (°C), precipitation (mm), wind speed at 100 m (m/s) | Hourly |

## Medallion architecture

<p align="center">
  <img src="docs/images/medallion_architecture.webp" alt="Original medallion architecture plan" width="760">
</p>

*Original AI-generated architecture illustration. The implemented Gold notebook retains 15-minute electricity prices and exports Parquet; SQL Server and Power BI are downstream targets. The diagram depicts the original plan rather than the exact current implementation.*

### Bronze — ingestion

- Retrieve historical electricity and weather data using Python and REST APIs.
- Preserve source values and column names in Parquet, with raw JSON where retained by the ingestion notebook.
- Record source URLs, load timestamps and run IDs.

### Silver — cleaning and standardization

- Standardize column names, data types, units and UTC timestamps.
- Check missing values, duplicate business keys, interval lengths and continuity.
- Preserve negative electricity prices and temperatures as valid observations.
- Convert timestamps to Swedish local time and assign morning records to the preceding charging night.
- Retain charging hours from 22:00 to 06:00, with separate full-day datasets available from the SE2 pipeline for optional machine learning.
- Validate matching electricity and weather hours before integration.

### Gold — integration and dimensional modelling

The Gold pipeline combines standardized Silver files across selected zones. Electricity timestamps are floored to an hourly UTC join key and matched with weather using a many-to-one left join on zone, hourly UTC timestamp and charging date. Unmatched electricity records fail validation.

The electricity-weather fact retains the original **15-minute granularity**. No hourly price aggregation is performed. Hourly and daily summaries can be calculated downstream. Hourly weather values are repeated across the four corresponding electricity intervals; precipitation totals must therefore be calculated at hourly grain to avoid double counting.

## Dimensional model

<p align="center">
  <img src="docs/images/database_schema.webp" alt="Original fact and dimension relationship diagram" width="850">
</p>

*Original schema sketch. The current notebook uses integer dimension keys, `fact_electricity_weather` instead of `fact_weather`, original interval prices instead of average prices, and charging costs in SEK instead of EUR. The table definitions below reflect the updated notebook.*

| Table | Grain | Expected rows per zone | Expected rows, three zones |
| --- | --- | ---: | ---: |
| `fact_electricity_weather` | One 15-minute interval per zone | 11,680 | 35,040 |
| `fact_charging` | One charging night per zone | 365 | 1,095 |
| `dim_zone` | One row per zone | 1 | 3 |
| `dim_date` | One row per charging date | 365 | 365 |
| `dim_time` | One row per quarter-hour of local clock time | 96 | 96 |

Counts are expected for complete, aligned inputs, not measured results for all three zones. The spring and autumn clock changes produce seven- and nine-hour charging nights respectively.

Both facts share zone and charging-date dimensions. The electricity-weather fact references interval start time; the charging fact references optimal start time. UTC timestamps distinguish repeated local times during the autumn clock change.

## Charging optimization

Each 15-minute charging interval consumes:

$$E_{interval} = 10\ \text{kW} \times 0.25\ \text{h} = 2.5\ \text{kWh}$$

The cost of each interval is its electricity price multiplied by 2.5 kWh. A four-hour charging session requires 16 consecutive intervals. The baseline uses the first 16 intervals of the night, and a rolling sum identifies the cheapest valid window.

$$\text{Savings} = \text{Baseline cost} - \text{Optimal cost}$$

The nightly fact records baseline cost, optimal cost, savings, energy consumption and optimal start/end timestamps. Costs represent the supplied spot prices; additional network fees and other charges are not modelled separately.

## Data quality

Gold validation checks expected row counts, missing values, duplicate business keys, foreign-key integrity, complete weather matches, four-hour charging duration, 40 kWh energy consumption and consistency of savings calculations. Exported Parquet tables are read back and reconciled with the in-memory data.

## Running the project

Install the Python dependencies:

```bash
pip install pandas numpy requests pyarrow tqdm jupyter
```

Open the notebooks from the `notebooks/` directory and run them in order. The SE2 workflow uses:

1. `01_bronze_electricity_SE2.ipynb`
2. `02_bronze_weather_SE2.ipynb`
3. `03_silver_SE2.ipynb`
4. `04_gold.ipynb`

The Gold notebook currently defaults to `zones = ["SE2"]`. Once the other Silver datasets are aligned to the same schema, filenames, date range and charging window, set `zones = ["SE2", "SE3", "SE4"]` and rerun. Gold tables are saved under `data/gold/`.

## Reporting and future work

SQL Server publishing and Power BI dashboards are planned downstream steps. Reporting will focus on regional and seasonal price differences, nightly charging costs, savings and weather relationships. Electricity price forecasting is an optional extension using the full-day Silver datasets.

## Technologies

Python · Pandas · NumPy · REST APIs · Parquet · Jupyter · Git · GitHub

Planned reporting stack: SQL Server · Power BI
