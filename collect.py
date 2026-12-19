import requests, pandas as pd, pathlib, datetime as dt

DATA = pathlib.Path("data"); DATA.mkdir(exist_ok=True)
today = dt.date.today().isoformat()

BOROUGHS = {"Manhattan": (40.78, -73.97), "Brooklyn": (40.65, -73.95),
            "Queens": (40.73, -73.79), "Bronx": (40.85, -73.87),
            "Staten Island": (40.58, -74.15)}

# 1) Crashes from the last 7 days (overlap removed later by collision_id)
since = (dt.date.today() - dt.timedelta(days=14)).isoformat()
r = requests.get("https://data.cityofnewyork.us/resource/h9gi-nx95.json",
                 params={"$where": f"crash_date >= '{since}T00:00:00'", "$limit": 50000})
crashes = pd.DataFrame(r.json())
crashes.to_csv(DATA / f"crashes_{today}.csv", index=False)

# 2) Hourly weather per borough, last 3 days
frames = []
for name, (lat, lon) in BOROUGHS.items():
    w = requests.get("https://api.open-meteo.com/v1/forecast", params={
        "latitude": lat, "longitude": lon, "past_days": 7, "forecast_days": 1,
        "hourly": "temperature_2m,precipitation,rain,snowfall,wind_speed_10m,weather_code",
        "timezone": "America/New_York"}).json()
    df = pd.DataFrame(w["hourly"]); df["borough"] = name
    frames.append(df)
pd.concat(frames).to_csv(DATA / f"weather_{today}.csv", index=False)

# 3) Proof of collection
with open(DATA / "collection_log.csv", "a") as f:
    f.write(f"{today},{len(crashes)},{sum(len(x) for x in frames)}\n")
print("Done:", today, len(crashes), "crashes")