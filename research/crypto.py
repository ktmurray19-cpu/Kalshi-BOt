"""Bitcoin / Ethereum 'above $X at time T' markets vs an options-style fair price.

Fair price: P(price at expiry > strike) from today's spot and recent realized volatility
(lognormal, no drift). Spot and volatility come from Coinbase 5-minute candles.
Kalshi settles on CF Benchmarks' index (60-second average), which tracks Coinbase closely.
Walk-forward by week. Writes state/research_crypto.md.
"""
import itertools
import math
import os
import sys
import time
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from research.common import best_trade, book_at, load, norm_cdf, report, ts  # noqa: E402

HOURS = [1, 2, 3, 6, 12, 20]
VOL_SCALE = [0.8, 1.0, 1.25, 1.5]
WEIGHTS = [1.0, 0.75, 0.5]
EDGES = [0.02, 0.04, 0.07, 0.1]
SIDES = ["both", "yes", "no"]
PAIRS = {"KXBTCD": "BTC-USD", "KXETHD": "ETH-USD"}


def coinbase(product, start, end):
    """5-minute closes as sorted [(unix_ts, close)]."""
    out = {}
    t = start
    while t < end:
        stop = min(t + timedelta(minutes=5 * 299), end)
        for i in range(6):
            try:
                r = requests.get(f"https://api.exchange.coinbase.com/products/{product}/candles",
                                 params={"granularity": 300, "start": t.isoformat(), "end": stop.isoformat()},
                                 headers={"User-Agent": "research"}, timeout=30)
                if r.status_code == 200:
                    for c in r.json():
                        out[int(c[0])] = float(c[4])
                    break
            except requests.RequestException:
                pass
            time.sleep(2 * (i + 1))
        t = stop
        time.sleep(0.25)
    return sorted(out.items())


def week_of(unix):
    d = datetime.fromtimestamp(unix, timezone.utc).date()
    y, w, _ = d.isocalendar()
    return f"{y}-W{w:02d}"


def main():
    sections = []
    for series, product in PAIRS.items():
        data = load(series)
        if not data:
            sections.append(f"# {series}\n\nNo Kalshi history downloaded yet.\n")
            continue
        closes = [ts(m["close_time"]) for d in data.values() for m in d["markets"]]
        start = datetime.fromtimestamp(min(closes), timezone.utc) - timedelta(days=9)
        end = datetime.fromtimestamp(max(closes), timezone.utc)
        px = coinbase(product, start, end)
        if len(px) < 1000:
            sections.append(f"# {series}\n\nCould not download {product} prices from Coinbase ({len(px)} candles).\n")
            continue
        times = [p[0] for p in px]
        rets = [math.log(px[i][1] / px[i - 1][1]) for i in range(1, len(px))]

        def spot(t):
            i = bisect_right(times, t) - 1
            return px[i][1] if i >= 0 and t - times[i] < 900 else None

        def vol_per_sqrt_sec(t, days=7):
            i = bisect_right(times, t) - 1
            j = bisect_right(times, t - days * 86400)
            r = rets[max(j, 0):max(i, 0)]
            if len(r) < 500:
                return None
            return math.sqrt(sum(x * x for x in r) / len(r) / 300.0)

        # Build every tradable situation once: (hour, week) -> list of option lists per event
        opts = defaultdict(list)
        n_events = 0
        for ev, d in data.items():
            ms = [m for m in d["markets"] if m.get("strike_type") == "greater" and m.get("floor") is not None]
            if not ms:
                continue
            close = max(ts(m["close_time"]) for m in ms)
            n_events += 1
            for h in HOURS:
                cut = close - h * 3600
                s, v = spot(cut), vol_per_sqrt_sec(cut)
                if not s or not v:
                    continue
                tau = close - cut
                rows = []
                for m in ms:
                    c = book_at(d["candles"].get(m["ticker"]), cut)
                    if not c:
                        continue
                    bid, ask = c[1], c[2]
                    won = m["result"] == "yes"
                    k = float(m["floor"])
                    qs = [norm_cdf(math.log(s / k) / (v * sc * math.sqrt(tau))) for sc in VOL_SCALE]
                    rows.append((bid, ask, won, qs))
                if rows:
                    opts[(h, week_of(close))].append(rows)

        weeks = sorted({w for _, w in opts})
        results = {}
        for h, si, w, e, side in itertools.product(HOURS, range(len(VOL_SCALE)), WEIGHTS, EDGES, SIDES):
            by = defaultdict(list)
            for wk in weeks:
                for rows in opts.get((h, wk), []):
                    o = []
                    for bid, ask, won, qs in rows:
                        q = qs[si]
                        mid = (bid + ask) / 2
                        o.append(("yes", ask, mid, q, won))
                        o.append(("no", 1 - bid, 1 - mid, 1 - q, not won))
                    t = best_trade(o, w, e, side)
                    if t:
                        by[wk].append(t)
            results[(h, si, w, e, side)] = by

        def describe(p):
            h, si, w, e, side = p
            return f"{h}h before expiry, volatility x{VOL_SCALE[si]}, formula weight {w}, min edge {e}, buys {side}"

        notes = [f"{n_events} settled Kalshi events, {len(weeks)} weeks, {product} 5-minute prices from Coinbase.",
                 "Fair value = chance the price ends above the strike, from current price and last-7-day volatility.",
                 "One trade per event (the biggest edge). Each week is traded with settings chosen on earlier weeks."]
        text, _ = report(f"{series}: crypto above/below", results, weeks, describe, notes, warmup=3)
        sections.append(text)
    os.makedirs("state", exist_ok=True)
    open("state/research_crypto.md", "w").write("\n".join(sections))
    print("\n".join(sections)[:6000])


if __name__ == "__main__":
    main()
