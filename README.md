# RiskRadar: Weather-Aware Traffic Crash Risk Prediction in NYC

COMP-670-AH2 Big Data Systems, Rivier University, Fall 2026
Student: Ujwal Komarakunta | Professor: Dr. Bhumip Khasnabish

RiskRadar forecasts the chance of at least one police-reported traffic crash for every
New York City zip code, every hour, and tests whether weather improves that forecast.

## Key results

| Result | Value |
|---|---|
| Crashes joined to hourly weather | 448,694 (Jan 2022 to Nov 2026) |
| Zip-hour table | 7,646,400 rows (180 zips x 42,480 hours) |
| Held-out 2026 test ROC-AUC | Baseline 0.699, GBT 0.707, GBT + weather 0.707 |
| Lift in top 5% of zip-hours (test) | 2.83x |
| Live validation, 31 days (Nov 6 to Dec 6, 2026) | GBT 0.708, GBT + weather 0.709 |
| Weather effect, season-controlled | Snow +6.8%, rain +3 to 4%, freezing +3.2% |
| Deviance explained by resolution | Zip-hour 8.8%, zip-day 29.0%, borough-hour 42.3% |
| Spark scalability, 1 to 16 cores | 32.1 s to 10.5 s (3.07x) |
| Calibration | Correct ranking; probabilities 6 to 11% high (2026 base rate is lower) |

Main finding: weather adds a small, uniform uplift but does not change which zip codes
are riskiest. The resolution you predict at matters far more.

## Data sources

- NYC Open Data, Motor Vehicle Collisions (dataset `h9gi-nx95`, Socrata API)
- Open-Meteo archive and forecast APIs, hourly weather for one point per borough

No API keys are needed. Raw and processed data are not stored in this repo (size);
they are rebuilt by the scripts below. Only the collection and freshness logs are kept.

## Repository layout

| Path | Purpose |
|---|---|
| `download_history.py` | Monthly paged download of historical crashes and weather, with retries and resume |
| `collect.py` | Daily collector: last 14 days of crashes, last 7 days of weather (overlapping, idempotent) |
| `freshness_check.py` | Flags the data STALE if the newest crash is more than 7 days old |
| `run_collect.bat` | Runs the collector and freshness check; scheduled daily with Windows Task Scheduler |
| `scale_test.py` | Spark window-function benchmark used for the scalability test |
| `02_profile` ... `12_calibration` notebooks | Profiling, cleaning, zip-hour table (Spark), features, models, history features, scalability, resolution test, live validation, map, calibration |
| `results/` | Result tables (CSV), `risk_map.html` |
| `screenshots/` | Spark UI and map screenshots |
| `slides/` | Final presentation |

## How to run

1. Install Java 17+ and Anaconda.
2. `conda create -n riskradar python=3.11` then `conda activate riskradar`
3. `pip install -r requirements.txt`
4. `python download_history.py` (historical data)
5. Run the notebooks in order, 02 to 12, in JupyterLab.
6. Optional: schedule `run_collect.bat` daily for live data.

Spark runs in local mode (`local[*]`, 6 GB driver, 32 shuffle partitions).
Time-based split: train Jan 2022 to Jun 2025, validation Jul to Dec 2025, test Jan to Nov 5 2026.

## Limitations

Weather is per borough, not per zip. Crashes are police-reported. Probabilities run
slightly high on 2026 data. Not benchmarked against commercial traffic sources.
