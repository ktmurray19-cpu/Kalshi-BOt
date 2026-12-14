"""The afternoon thermometer: trading daily-high markets with today's observed readings.

Once the temperature has reached T, any bracket entirely below T cannot win, and by late
afternoon the bracket holding the current max usually wins. If prices lag the thermometer,
that is an edge that does not depend on forecasting.

Readings: Iowa Environmental Mesonet ASOS archive (same airport stations Kalshi settles on).
Caution: hourly readings are converted from Celsius and can differ from the official daily
max by about 1°F, so every rule keeps a safety margin, which is one of the tested settings.
Writes state/research_thermo.md.
"""
import csv
import gzip
import glob
import io
import itertools
import json
import os
import sys
import time
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from research.common import best_trade, book_at, report, ts  # noqa: E402
import model  # noqa: E402
from weather import event_date  # noqa: E402

HOURS = [10, 8, 7, 6, 5, 4, 3, 2]        # hours before the market closes (close = local midnight)
MARGINS = [0, 1, 2]                       # °F of safety below the observed max
SIGMAS = [0.6, 1.0, 1.5]                  # spread of "how much higher can it still go"
WEIGHTS = [1.0, 0.75, 0.5]
EDGES = [0.02, 0.04, 0.07, 0.1]
SIDES = ["both", "yes", "no"]
CACHE = "data/asos_cache.json"


def asos(station, start, end):
    """[(unix_ts, temp_F)] for one station."""
    sid = station[1:] if station.startswith("K") else station
    for i in range(5):
        try:
            r = requests.get("https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py", params={
                "station": sid, "data": "tmpf", "tz": "Etc/UTC", "format": "onlycomma", "latlon": "no",
                "missing": "empty", "trace": "empty", "report_type": "3,4",
                "year1": start.year, "month1": start.month, "day1": start.day,
                "year2": end.year, "month2": end.month, "day2": end.day}, timeout=180,
                headers={"User-Agent": "research"})
            if r.ok:
                out = []
                for row in csv.DictReader(io.StringIO(r.text)):
                    try:
                        t = datetime.strptime(row["valid"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
                        out.append((int(t.timestamp()), float(row["tmpf"])))
                    except (ValueError, KeyError, TypeError):
                        pass
                return sorted(out)
        except requests.RequestException:
            pass
        time.sleep(10 * (i + 1))
    return []


def main():
    fh = json.load(open("data/forecast_hist.json")) if os.path.exists("data/forecast_hist.json") else {}
    stations = {s: v["station"] for s, v in fh.items()}
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    opts = defaultdict(list)
    used = 0
    for path in sorted(glob.glob("data/hist/*.json.gz")):
        series = os.path.basename(path).split(".")[0]
        sid = stations.get(series)
        if not sid:
            continue
        data = json.load(gzip.open(path, "rt"))
        days = sorted(d for d in (event_date(e) for e in data) if d)
        if not days:
            continue
        if sid not in cache:
            obs = asos(sid, days[0] - timedelta(days=1), days[-1] + timedelta(days=2))
            cache[sid] = obs
            json.dump(cache, open(CACHE, "w"))
            print(f"{series} {sid}: {len(obs)} readings")
        obs = cache[sid]
        if len(obs) < 1000:
            continue
        times = [o[0] for o in obs]
        for ev, d in data.items():
            ms = [m for m in d["markets"] if m.get("strike_type") in ("between", "greater", "less")]
            if not ms or not any(d["candles"].values()):
                continue
            close = max(ts(m["close_time"]) for m in ms)
            day_start = close - 24 * 3600 + 60          # close is one minute before local-standard midnight
            used += 1
            for h in HOURS:
                cut = close - h * 3600
                i0, i1 = bisect_right(times, day_start), bisect_right(times, cut)
                seen = [obs[i][1] for i in range(i0, i1)]
                if len(seen) < 6:
                    continue
                hi = max(seen)
                rows = []
                for m in ms:
                    c = book_at(d["candles"].get(m["ticker"]), cut)
                    if c:
                        rows.append((m, c[1], c[2], m["result"] == "yes"))
                if rows:
                    opts[(h, ev.split("-")[-1][:5])].append((hi, h, rows))
    months = sorted({mo for _, mo in opts}, key=lambda s: (s[:2], ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL",
                                                                  "AUG", "SEP", "OCT", "NOV", "DEC"].index(s[2:5])))
    results = {}
    for h, mg, sg in itertools.product(HOURS, MARGINS, SIGMAS):
        prepared = defaultdict(list)          # month -> option lists (probabilities computed once)
        for mo in months:
            for hi, hh, rows in opts.get((h, mo), []):
                floor = int(round(hi)) - mg          # the official max can't be below this
                # remaining rise: shrinks as the day ends
                dist = model.temp_distribution(floor + 0.5, sg * max(hh - 2, 1) / 4 + 0.5, floor)
                o = []
                for m, bid, ask, won in rows:
                    q = model.bracket_prob(dist, m["strike_type"], m.get("floor"), m.get("cap"))
                    if q is None:
                        continue
                    mid = (bid + ask) / 2
                    o += [("yes", ask, mid, q, won), ("no", 1 - bid, 1 - mid, 1 - q, not won)]
                if o:
                    prepared[mo].append(o)
        for w, e, side in itertools.product(WEIGHTS, EDGES, SIDES):
            by = defaultdict(list)
            for mo, lists in prepared.items():
                for o in lists:
                    t = best_trade(o, w, e, side)
                    if t:
                        by[mo].append(t)
            results[(h, mg, sg, w, e, side)] = by

    def describe(p):
        h, mg, sg, w, e, side = p
        return (f"{h}h before close, safety margin {mg}°F, late-rise spread {sg}, formula weight {w}, "
                f"min edge {e}, buys {side}")

    notes = [f"{used} city-days with hourly prices and airport readings.",
             "At each check time: highest reading so far today -> the official high can't be lower (minus a "
             "safety margin) -> chance of each bracket -> compare with the market.",
             "One trade per city-day. Each month traded with settings chosen on earlier months."]
    text, _ = report("Afternoon thermometer: daily highs", results, months, describe, notes, warmup=3)
    open("state/research_thermo.md", "w").write(text)
    print(text[:6000])


if __name__ == "__main__":
    main()
