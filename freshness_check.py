import glob
import os
import datetime as dt
import pandas as pd

# 1. Find the newest crash date across all daily crash files
latest = None
for f in sorted(glob.glob("data/crashes_2*.csv")):
    try:
        d = pd.to_datetime(pd.read_csv(f, usecols=["crash_date"])["crash_date"], errors="coerce").max()
    except Exception:
        continue
    if pd.notna(d) and (latest is None or d > latest):
        latest = d

# 2. Compare with today. NYC's feed normally lags about 4 days.
today = dt.date.today()
if latest is None:
    lag, status, latest_txt = -1, "NO_DATA", "none"
else:
    lag = (today - latest.date()).days
    status = "OK" if lag <= 7 else "STALE"
    latest_txt = str(latest.date())

# 3. Append one row to the freshness log
log = "data/freshness_log.csv"
new = not os.path.exists(log)
with open(log, "a") as fh:
    if new:
        fh.write("run_date,latest_crash_date,lag_days,status\n")
    fh.write(f"{today},{latest_txt},{lag},{status}\n")

print(f"FRESHNESS {status}: newest crash {latest_txt}, {lag} days old (limit 7)")
if status != "OK":
    print("WARNING: NYC crash feed may have stopped updating, so new data would be stale.")