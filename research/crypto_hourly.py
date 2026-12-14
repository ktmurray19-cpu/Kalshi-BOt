"""Hourly crypto markets at minute resolution: Kalshi's price vs the options-math fair value.

For each hourly event and each check time (M minutes before expiry):
  spot  = Coinbase 1-minute close at that moment
  vol   = realized volatility of 1-minute returns over a trailing window
  fair  = P(price at expiry > strike) = N( ln(spot/strike) / (vol * sqrt(time left)) )
then the usual rules: blend with the market, minimum edge after fees, one trade per event.
Walk-forward by week. Writes state/research_crypto_hourly.md.
"""
import gzip
import itertools
import json
import math
import os
import sys
import time
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from research.common import best_trade, norm_cdf, report  # noqa: E402

MINUTES = [50, 40, 30, 20, 15, 10, 5]
WINDOWS = [60, 360, 1440]           # minutes of history used for volatility
SCALES = [0.8, 1.0, 1.25]
WEIGHTS = [1.0, 0.75, 0.5]
EDGES = [0.02, 0.03, 0.05, 0.08]
SIDES = ["both", "yes", "no"]
PAIRS = {"KXBTCD": "BTC-USD", "KXETHD": "ETH-USD"}


def coinbase_1m(product, start, end):
    out = {}
    t = start
    while t < end:
        stop = min(t + timedelta(minutes=299), end)
        for i in range(6):
            try:
                r = requests.get(f"https://api.exchange.coinbase.com/products/{product}/candles",
                                 params={"granularity": 60, "start": t.isoformat(), "end": stop.isoformat()},
                                 headers={"User-Agent": "research"}, timeout=30)
                if r.status_code == 200:
                    for c in r.json():
                        out[int(c[0]) + 60] = float(c[4])      # keyed by the minute's END time
                    break
            except requests.RequestException:
                pass
            time.sleep(2 * (i + 1))
        t = stop
        time.sleep(0.2)
    return sorted(out.items())


def week_of(unix):
    y, w, _ = datetime.fromtimestamp(unix, timezone.utc).date().isocalendar()
    return f"{y}-W{w:02d}"


def quote_at(rows, t, max_age=900):
    best = None
    for r in rows:
        if r[0] <= t:
            best = r
        else:
            break
    if best and t - best[0] <= max_age and 0 <= best[1] < best[2] <= 1:
        return best
    return None


def main():
    sections = []
    for series, product in PAIRS.items():
        path = f"data/markets/{series}_1m.json.gz"
        if not os.path.exists(path):
            sections.append(f"# {series}\n\nNo minute data yet.\n")
            continue
        data = json.load(gzip.open(path, "rt"))
        closes = [v["close"] for v in data.values()]
        px = coinbase_1m(product, datetime.fromtimestamp(min(closes), timezone.utc) - timedelta(days=1, hours=2),
                         datetime.fromtimestamp(max(closes), timezone.utc))
        if len(px) < 5000:
            sections.append(f"# {series}\n\nCoinbase 1-minute prices unavailable ({len(px)}).\n")
            continue
        times = [p[0] for p in px]
        lr = [0.0] + [math.log(px[i][1] / px[i - 1][1]) for i in range(1, len(px))]
        cum2 = [0.0]
        for x in lr:
            cum2.append(cum2[-1] + x * x)

        def spot(t):
            i = bisect_right(times, t) - 1
            return px[i][1] if i >= 0 and t - times[i] <= 120 else None

        def vol(t, window_min):
            i = bisect_right(times, t)
            j = bisect_right(times, t - window_min * 60)
            n = i - j
            if n < window_min * 0.8:
                return None
            return math.sqrt((cum2[i] - cum2[j]) / n / 60.0)     # per sqrt(second)

        prepared = {}
        brier = defaultdict(lambda: [0.0, 0.0, 0])
        for M, W, si in itertools.product(MINUTES, WINDOWS, range(len(SCALES))):
            by = defaultdict(list)
            for ev, v in data.items():
                close = v["close"]
                cut = close - M * 60
                s, sg = spot(cut), vol(cut, W)
                if not s or not sg:
                    continue
                o = []
                for k, st in v["strikes"].items():
                    q = quote_at(st["rows"], cut)
                    if not q:
                        continue
                    fair = norm_cdf(math.log(s / float(k)) / (sg * SCALES[si] * math.sqrt(M * 60)))
                    won = st["result"] == "yes"
                    mid = (q[1] + q[2]) / 2
                    o += [("yes", q[2], mid, fair, won), ("no", 1 - q[1], 1 - mid, 1 - fair, not won)]
                    if SCALES[si] == 1.0 and W == 360:
                        b = brier[M]
                        b[0] += (fair - won) ** 2
                        b[1] += (mid - won) ** 2
                        b[2] += 1
                if o:
                    by[week_of(close)].append(o)
            prepared[(M, W, si)] = by
        results = {}
        for (M, W, si), by in prepared.items():
            for w, e, side in itertools.product(WEIGHTS, EDGES, SIDES):
                res = defaultdict(list)
                for wk, lists in by.items():
                    for o in lists:
                        t = best_trade(o, w, e, side)
                        if t:
                            res[wk].append(t)
                results[(M, W, si, w, e, side)] = res
        weeks = sorted({wk for by in prepared.values() for wk in by})

        def describe(p):
            M, W, si, w, e, side = p
            return (f"{M} min before expiry, volatility from last {W} min x{SCALES[si]}, formula weight {w}, "
                    f"min edge {e}, buys {side}")

        acc = [f"| {M} | {b[2]} | {b[0]/b[2]:.4f} | {b[1]/b[2]:.4f} |" for M, b in sorted(brier.items()) if b[2]]
        notes = [f"{len(data)} hourly events with minute-level books; {product} 1-minute prices from Coinbase.",
                 "Accuracy on strikes in play (Brier, lower is better): formula vs Kalshi mid", "",
                 "| minutes before expiry | strike-checks | formula | Kalshi |", "|---|---|---|---|"] + acc
        text, _ = report(f"{series}: hourly above/below, minute resolution", results, weeks, describe, notes, warmup=3)
        sections.append(text)
    open("state/research_crypto_hourly.md", "w").write("\n".join(sections))
    print("\n".join(sections)[:8000])


if __name__ == "__main__":
    main()
