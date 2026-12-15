
import pandas as pd

gold_check = pd.read_parquet("electricity_weather_gold.parquet")

print("Saved Gold rows:", len(gold_check))
print("Columns:", gold_check.columns.tolist())
print("Missing temperature:", gold_check["temperature_c"].isna().sum())

