import requests, pandas as pd, pathlib, datetime as dt, time

OUT = pathlib.Path("data/history")
PARTS = OUT / "parts"
PARTS.mkdir(parents=True, exist_ok=True)

START = dt.date(2022, 1, 1)
END = dt.date.today() - dt.timedelta(days=6)

def get_json(url, params, tries=5):
    """GET with retries so one slow response doesn't kill the whole run."""
    for attempt in range(1, tries + 1):
        try:
            r = requests.get(url, params=params, timeout=90)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            print(f"   retry {attempt}/{tries} after error: {type(e).__name__}")
            time.sleep(5 * attempt)
    raise RuntimeError("Request failed after retries: " + url)

# ---------- 1) Crashes, one month at a time ----------
URL = "https://data.cityofnewyork.us/resource/h9gi-nx95.json"
COLS = ("collision_id,crash_date,crash_time,borough,zip_code,latitude,longitude,"
        "number_of_persons_injured,number_of_persons_killed")

cur = START
while cur <= END:
    nxt = (cur.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
    upper = min(nxt, END + dt.timedelta(days=1))
    part = PARTS / f"crashes_{cur:%Y-%m}.csv"
    if part.exists():
        print("have", cur.strftime("%Y-%m"))
    else:
        batch = get_json(URL, {
            "$select": COLS,
            "$where": f"crash_date >= '{cur}T00:00:00' and crash_date < '{upper}T00:00:00'",
            "$order": "collision_id",
            "$limit": 50000})
        if batch:
            pd.DataFrame(batch).to_csv(part, index=False)
        print("got ", cur.strftime("%Y-%m"), len(batch))
    cur = nxt

files = sorted(PARTS.glob("crashes_*.csv"))
crashes = pd.concat((pd.read_csv(f, dtype=str) for f in files), ignore_index=True)
crashes = crashes.drop_duplicates(subset="collision_id")
crashes.to_csv(OUT / "crashes_history.csv", index=False)
print("Crashes total:", len(crashes))

# ---------- 2) Hourly weather per borough ----------
BOROUGHS = {"Manhattan": (40.78, -73.97), "Brooklyn": (40.65, -73.95),
            "Queens": (40.73, -73.79), "Bronx": (40.85, -73.87),
            "Staten Island": (40.58, -74.15)}

frames = []
for name, (lat, lon) in BOROUGHS.items():
    part = PARTS / f"weather_{name.replace(' ', '_')}.csv"
    if part.exists():
        df = pd.read_csv(part)
    else:
        w = get_json("https://archive-api.open-meteo.com/v1/archive", {
            "latitude": lat, "longitude": lon,
            "start_date": START.isoformat(), "end_date": END.isoformat(),
            "hourly": "temperature_2m,precipitation,rain,snowfall,wind_speed_10m,weather_code",
            "timezone": "America/New_York"})
        df = pd.DataFrame(w["hourly"])
        df["borough"] = name
        df.to_csv(part, index=False)
        time.sleep(3)
    print("weather", name, len(df))
    frames.append(df)

pd.concat(frames).to_csv(OUT / "weather_history.csv", index=False)
print("Finished. Range:", START, "to", END)