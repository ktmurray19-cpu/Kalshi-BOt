"""Daily rain markets: 'Will it rain in <city> on <day>?' (any measurable precipitation).

Forecast: what the GFS and ECMWF models predicted ~48 hours ahead (Open-Meteo previous-runs
archive, `precipitation_previous_day2`), so nothing used was published after the bet.
A logistic model turns (how many models expect rain, how much, the city's recent rain rate)
into a probability. It is refit each month on earlier months only.
Writes state/research_rain.md.
"""
import itertools
import json
import math
import os
import sys
import time
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from research.common import best_trade, book_at, load, report, ts  # noqa: E402
from weather import event_date  # noqa: E402

HOURS = [30, 24, 18, 12, 6]
WEIGHTS = [1.0, 0.75, 0.5]
EDGES = [0.03, 0.06, 0.1, 0.15]
SIDES = ["both", "yes", "no"]
MODELS = ["gfs_seamless", "ecmwf_ifs025"]
CACHE = "data/rain_forecasts.json"


def get(url, params):
    for i in range(6):
        try:
            r = requests.get(url, params=params, headers={"User-Agent": "research"}, timeout=120)
            if r.ok:
                return r.json()
        except requests.RequestException:
            pass
        time.sleep(10 * (i + 1))
    return None


def geocode(name):
    j = get("https://geocoding-api.open-meteo.com/v1/search", {"name": name, "count": 5, "countryCode": "US"})
    res = (j or {}).get("results") or []
    return res[0] if res else None


def daily_precip(lat, lon, tzname, start, end):
    """{model: {date: total precip mm}} from forecasts issued ~2 days ahead."""
    std = ZoneInfo(tzname).utcoffset(datetime(2026, 1, 15))
    out = {}
    for model in MODELS:
        per = defaultdict(float)
        cnt = defaultdict(int)
        a = start
        while a <= end:
            b = min(a + timedelta(days=119), end)
            j = get("https://previous-runs-api.open-meteo.com/v1/forecast",
                    {"latitude": lat, "longitude": lon, "hourly": "precipitation_previous_day2", "models": model,
                     "timezone": "GMT", "start_date": a.isoformat(), "end_date": b.isoformat()})
            h = (j or {}).get("hourly") or {}
            for t, v in zip(h.get("time", []), h.get("precipitation_previous_day2", [])):
                if v is None:
                    continue
                d = (datetime.fromisoformat(t).replace(tzinfo=timezone.utc) + std).date().isoformat()
                per[d] += v
                cnt[d] += 1
            a = b + timedelta(days=1)
            time.sleep(1)
        out[model] = {d: round(v, 2) for d, v in per.items() if cnt[d] >= 20}
    return out


def logistic_fit(X, y, iters=60, l2=1.0):
    n = len(X[0])
    w = [0.0] * n
    for _ in range(iters):            # Newton steps
        g = [0.0] * n
        H = [[0.0] * n for _ in range(n)]
        for x, t in zip(X, y):
            z = sum(a * b for a, b in zip(w, x))
            p = 1 / (1 + math.exp(-max(min(z, 30), -30)))
            for i in range(n):
                g[i] += (p - t) * x[i]
                for j in range(n):
                    H[i][j] += p * (1 - p) * x[i] * x[j]
        for i in range(n):
            g[i] += l2 * w[i]
            H[i][i] += l2
        # solve H d = g
        A = [row[:] + [g[i]] for i, row in enumerate(H)]
        for i in range(n):
            p = max(range(i, n), key=lambda k: abs(A[k][i]))
            A[i], A[p] = A[p], A[i]
            for k in range(n):
                if k != i and A[i][i]:
                    f = A[k][i] / A[i][i]
                    for j in range(i, n + 1):
                        A[k][j] -= f * A[i][j]
        d = [A[i][n] / A[i][i] if A[i][i] else 0 for i in range(n)]
        w = [a - b for a, b in zip(w, d)]
        if max(abs(x) for x in d) < 1e-6:
            break
    return w


def main():
    data = load("KXRAIN")
    if not data:
        open("state/research_rain.md", "w").write("# Rain\n\nNo Kalshi history downloaded yet.\n")
        return
    # cities and dates
    cities = defaultdict(list)   # name -> [(day, market, candles)]
    for ev, d in data.items():
        day = event_date(ev)
        for m in d["markets"]:
            name = m.get("sub") or (m.get("title") or "").replace("Will it rain in ", "").split(" on ")[0]
            if day and name:
                cities[name].append((day, m, d["candles"].get(m["ticker"])))
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    for name, rows in sorted(cities.items()):
        if name in cache:
            continue
        g = geocode(name)
        if not g:
            print(f"{name}: not found")
            continue
        days = sorted(r[0] for r in rows)
        fc = daily_precip(g["latitude"], g["longitude"], g["timezone"], days[0] - timedelta(days=2), days[-1])
        cache[name] = {"lat": g["latitude"], "lon": g["longitude"], "tz": g["timezone"], "fc": fc}
        json.dump(cache, open(CACHE, "w"))
        print(f"{name}: {len(rows)} days, forecasts {[len(v) for v in fc.values()]}")

    # build samples
    samples = []   # (day, name, features, won, market, candles)
    for name, rows in cities.items():
        c = cache.get(name)
        if not c:
            continue
        hist = sorted(rows, key=lambda r: r[0])
        past = []
        for day, m, cs in hist:
            vals = [c["fc"].get(mod, {}).get(day.isoformat()) for mod in MODELS]
            vals = [v for v in vals if v is not None]
            won = m["result"] == "yes"
            if len(vals) == len(MODELS):
                recent = [w for dd, w in past if (day - dd).days <= 60]
                base = (sum(recent) + 1) / (len(recent) + 3)
                f = [1.0, sum(v >= 0.1 for v in vals) / len(vals), sum(v >= 1.0 for v in vals) / len(vals),
                     math.log1p(sum(vals) / len(vals)), math.log(base / (1 - base))]
                samples.append((day, name, f, won, m, cs))
            past.append((day, won))
    samples.sort(key=lambda s: s[0])
    months = sorted({s[0].strftime("%Y-%m") for s in samples})

    # monthly refit, strictly on earlier months
    probs = {}
    for mo in months:
        train = [s for s in samples if s[0].strftime("%Y-%m") < mo]
        if len(train) < 300:
            continue
        w = logistic_fit([s[2] for s in train], [1.0 if s[3] else 0.0 for s in train])
        for i, s in enumerate(samples):
            if s[0].strftime("%Y-%m") == mo:
                z = sum(a * b for a, b in zip(w, s[2]))
                probs[i] = 1 / (1 + math.exp(-max(min(z, 30), -30)))

    # accuracy: model vs market (Brier) at 24h
    br_m, br_k = [], []
    opts = defaultdict(list)
    for i, s in enumerate(samples):
        if i not in probs:
            continue
        day, name, f, won, m, cs = s
        close = ts(m["close_time"])
        for h in HOURS:
            c = book_at(cs, close - h * 3600)
            if not c:
                continue
            bid, ask = c[1], c[2]
            q = probs[i]
            mid = (bid + ask) / 2
            if h == 24:
                br_m.append((q - won) ** 2)
                br_k.append((mid - won) ** 2)
            opts[(h, day.strftime("%Y-%m"))].append(
                [("yes", ask, mid, q, won), ("no", 1 - bid, 1 - mid, 1 - q, not won)])
    results = {}
    for h, w, e, side in itertools.product(HOURS, WEIGHTS, EDGES, SIDES):
        by = defaultdict(list)
        for mo in months:
            for o in opts.get((h, mo), []):
                t = best_trade(o, w, e, side)
                if t:
                    by[mo].append(t)
        results[(h, w, e, side)] = by

    def describe(p):
        h, w, e, side = p
        return f"{h}h before close, formula weight {w}, min edge {e}, buys {side}"

    avg = lambda v: sum(v) / len(v) if v else float("nan")
    notes = [f"{len(samples)} city-days across {len(cities)} cities; forecasts issued ~48h ahead (no look-ahead).",
             f"Accuracy 24h before close (Brier, lower is better): model {avg(br_m):.3f} vs market {avg(br_k):.3f} "
             f"over {len(br_m)} city-days.",
             "Each market is its own trade. Each month traded with settings chosen on earlier months."]
    text, _ = report("KXRAIN: will it rain in <city> today", results, months[1:], describe, notes, warmup=2)
    open("state/research_rain.md", "w").write(text)
    print(text[:6000])


if __name__ == "__main__":
    main()
