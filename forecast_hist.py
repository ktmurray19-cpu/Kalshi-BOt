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

OUT = "data/forecast_hist.json"
MODELS = ["gfs_seamless", "ecmwf_ifs025", "icon_seamless", "gem_seamless"]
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
    for i in range(5):
        r = requests.get(url, params=params, headers={"User-Agent": config.USER_AGENT}, timeout=60)
        if r.status_code == 200:
            return r.json()
        time.sleep(5 * (i + 1))
    raise RuntimeError(f"{url} -> {r.status_code}: {r.text[:200]}")


def main():
    smap = station_map()
    series = sorted(os.path.basename(p).split(".")[0] for p in glob.glob("data/hist/*.json.gz"))
    out = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for s in series:
        sid = smap.get(s)
        if not sid:
            print(f"{s}: no station known, skipping")
            continue
        data = json.load(gzip.open(f"data/hist/{s}.json.gz", "rt"))
        days = sorted({event_date(e).isoformat() for e in data if event_date(e)})
        if not days:
            continue
        st = get(f"{config.NWS_BASE}/stations/{sid}")
        lon, lat = st["geometry"]["coordinates"][:2]
        tz = ZoneInfo(st["properties"]["timeZone"])
        std = tz.utcoffset(datetime(2026, 1, 15))
        start = (date.fromisoformat(days[0]) - timedelta(days=2)).isoformat()
        end = date.fromisoformat(days[-1]).isoformat()
        maxes = defaultdict(dict)
        for model in MODELS:
            try:
                j = get(API, {"latitude": lat, "longitude": lon, "hourly": "temperature_2m_previous_day1",
                              "models": model, "temperature_unit": "fahrenheit", "timezone": "GMT",
                              "start_date": start, "end_date": end})
            except RuntimeError as e:
                print(f"  {s} {model}: {e}")
                continue
            h = j.get("hourly") or {}
            per_day = defaultdict(list)
            for t, v in zip(h.get("time", []), h.get("temperature_2m_previous_day1", [])):
                if v is None:
                    continue
                local = datetime.fromisoformat(t).replace(tzinfo=timezone.utc) + std   # local standard time
                per_day[local.date().isoformat()].append(v)
            for d, vs in per_day.items():
                if len(vs) >= 20:
                    maxes[d][model] = round(max(vs), 1)
            time.sleep(1)
        out[s] = {"station": sid, "days": maxes}
        print(f"{s} ({sid}): forecasts for {len(maxes)} days")
    json.dump(out, open(OUT, "w"))


if __name__ == "__main__":
    main()
