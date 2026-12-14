"""Download what weather models forecast one day ahead, for every city-day in data/hist.

Source: Open-Meteo's previous-runs archive (free). `temperature_2m_previous_day1` is the value
each model predicted about 24 hours before that hour, so there is no look-ahead.
Writes data/forecast_hist.json: {series: {"station": sid, "days": {YYYY-MM-DD: {model: max_F}}}}
"""
import csv
import gzip
import glob
import json
import os
import time
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import requests

import config
from weather import event_date

LEAD = os.environ.get("LEAD", "1")          # forecast age in days: 1 = issued ~24h earlier, 2 = ~48h
FIELD = f"temperature_2m_previous_day{LEAD}"
OUT = "data/forecast_hist.json" if LEAD == "1" else f"data/forecast_hist_d{LEAD}.json"
MODELS = (["gfs_seamless", "ecmwf_ifs025", "icon_seamless", "gem_seamless"] if LEAD == "1"
          else ["gfs_seamless", "ecmwf_ifs025"])
API = "https://previous-runs-api.open-meteo.com/v1/forecast"


def station_map() -> dict:
    """series -> station id, from the bot's own logs."""
    out = {}
    for path in ("state/predictions.csv", "state/forecasts.csv"):
        if os.path.exists(path):
            with open(path) as fh:
                for r in csv.DictReader(fh):
                    out[r["event"].rsplit("-", 1)[0]] = r["station"]
    return out


def get(url, params=None):
    err = ""
    for i in range(6):
        try:
            r = requests.get(url, params=params, headers={"User-Agent": config.USER_AGENT}, timeout=120)
            if r.status_code == 200:
                return r.json()
            err = f"{r.status_code}: {r.text[:200]}"
        except requests.RequestException as e:
            err = str(e)[:200]
        time.sleep(10 * (i + 1))
    raise RuntimeError(f"{url} -> {err}")


def chunks(start: date, end: date, days: int = 90):
    while start <= end:
        stop = min(start + timedelta(days=days - 1), end)
        yield start.isoformat(), stop.isoformat()
        start = stop + timedelta(days=1)


def main():
    smap = station_map()
    series = sorted(os.path.basename(p).split(".")[0] for p in glob.glob("data/hist/*.json.gz"))
    out = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for s in series:
        sid = smap.get(s)
        if s in out and out[s].get("days"):
            continue
        if not sid:
            print(f"{s}: no station known, skipping")
            continue
        data = json.load(gzip.open(f"data/hist/{s}.json.gz", "rt"))
        days = sorted({event_date(e).isoformat() for e in data if event_date(e)})
        if not days:
            continue
        try:
            st = get(f"{config.NWS_BASE}/stations/{sid}")
        except RuntimeError as e:
            print(f"{s}: {e}")
            continue
        lon, lat = st["geometry"]["coordinates"][:2]
        tz = ZoneInfo(st["properties"]["timeZone"])
        std = tz.utcoffset(datetime(2026, 1, 15))
        start = date.fromisoformat(days[0]) - timedelta(days=2)
        end = date.fromisoformat(days[-1])
        maxes = defaultdict(dict)
        for model in MODELS:
            per_day = defaultdict(list)
            for a, b in chunks(start, end):
                try:
                    j = get(API, {"latitude": lat, "longitude": lon, "hourly": FIELD,
                                  "models": model, "temperature_unit": "fahrenheit", "timezone": "GMT",
                                  "start_date": a, "end_date": b})
                except RuntimeError as e:
                    print(f"  {s} {model} {a}: {e}")
                    continue
                h = j.get("hourly") or {}
                for t, v in zip(h.get("time", []), h.get(FIELD, [])):
                    if v is None:
                        continue
                    local = datetime.fromisoformat(t).replace(tzinfo=timezone.utc) + std   # local standard time
                    per_day[local.date().isoformat()].append(v)
                time.sleep(1)
            for d, vs in per_day.items():
                if len(vs) >= 20:
                    maxes[d][model] = round(max(vs), 1)
        out[s] = {"station": sid, "days": maxes}
        json.dump(out, open(OUT, "w"))          # save after every city
        print(f"{s} ({sid}): forecasts for {len(maxes)} days")


if __name__ == "__main__":
    main()
