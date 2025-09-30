import os
import pandas as pd

os.chdir(os.path.dirname(os.path.abspath(__file__)))

cities_df = pd.read_csv("cities.csv")
restaurants_df = pd.read_csv("eastern_saudi_places.csv")

cities_df["City"] = cities_df["City"].str.strip().str.lower()
restaurants_df["city_name"] = restaurants_df["city_name"].str.strip().str.lower()

print("Cities in population dataset:", cities_df["City"].unique())
print("Cities in restaurant dataset:", restaurants_df["city_name"].unique())
print("\nNumber of restaurants per city:")
print(restaurants_df["city_name"].value_counts())

target_cities = ['dammam', 'khobar', 'jubail', 'ras tanura']

cities_df = cities_df[cities_df["City"].isin(target_cities)]
restaurants_df = restaurants_df[restaurants_df["city_name"].isin(target_cities)]

def get_main_type(tags):
    if isinstance(tags, str):
        return tags.split('|')[0]
    return 'unknown'

restaurants_df['main_food_type'] = restaurants_df['tags'].apply(get_main_type)


grouped = restaurants_df.groupby(["city_name", "main_food_type"]).size().reset_index(name="restaurant_count")

merged = grouped.merge(cities_df, left_on="city_name", right_on="City", how="left")
merged["people_per_restaurant"] = merged["Population"] / merged["restaurant_count"]

def classify_demand(ppr):
    if ppr > 50000:
        return "High Demand"
    elif ppr > 15000:
        return "Moderate Demand"
    else:
        return "Saturated Market"

merged["market_status"] = merged["people_per_restaurant"].apply(classify_demand)

final_result = merged[["city_name", "main_food_type", "market_status"]]

print("\nFinal Market Analysis:")
print(final_result)

final_result.to_json("foodscope/public/market_data.json", orient="records")

