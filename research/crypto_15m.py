"""15-minute crypto up/down markets: Kalshi's price vs a fair-value formula, minute by minute.

Each market: YES wins if the price at the end (60s average) >= the target (the start price).
At a check time with M minutes left:
  spot  = Coinbase 1-minute close, minus the typical Coinbase-vs-Kalshi-index gap (from markets
          that already settled, so no peeking)
  vol   = realized volatility of 1-minute returns over a trailing window
  fair  = P(end >= target) = N( ln(spot/target) / (vol * sqrt(time left)) )
Kalshi's quote must be from that same minute (no stale prices).

Two versions are tested:
  lag 0: formula uses the Coinbase price from the same minute as Kalshi's quote
  lag 1: formula uses the Coinbase price from one minute EARLIER (a handicap: if the edge
         survives this, it is not just "we saw the price a few seconds before Kalshi did")
Plus market-only rules (buy the favorite or the underdog in a price band), no formula.
Walk-forward by week. Writes state/research_crypto_15m.md.
"""
import gzip
import itertools
import json
import math
import os
import statistics as st
import sys
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from research.common import best_trade, calibration, cost_of, norm_cdf, report  # noqa: E402
from research.crypto_hourly import coinbase_1m, week_of  # noqa: E402
from research.index_daily import yahoo  # noqa: E402

LEFT = [13, 10, 7, 5, 3, 2]          # minutes left in the 15-minute window
WINDOWS = [30, 120, 720]
SCALES = [0.8, 1.0, 1.25]
WEIGHTS = [1.0, 0.75, 0.5]
EDGES = [0.02, 0.03, 0.05, 0.08]
SIDES = ["both", "yes", "no"]
BANDS = [(0.55, 0.7), (0.7, 0.85), (0.85, 0.95), (0.05, 0.15), (0.15, 0.3), (0.3, 0.45)]
PAIRS = {"KXBTC15M": "BTC-USD", "KXETH15M": "ETH-USD", "KXSOL15M": "SOL-USD", "KXINX15M": "^GSPC"}


def quote(rows, t):
    for r in rows:
        if r[0] == t and 0 <= r[1] < r[2] <= 1:
            return r
    return None


def analyse(series, product):
    path = f"data/markets/{series}_15m.json.gz"
    if not os.path.exists(path):
        return f"# {series}\n\nNo data yet.\n", None
    data = json.load(gzip.open(path, "rt"))
    data = {k: v for k, v in data.items() if v.get("strike") and v.get("rows")}
    if len(data) < 500:
        return f"# {series}\n\nOnly {len(data)} markets.\n", None
    lo = datetime.fromtimestamp(min(v["open"] for v in data.values()), timezone.utc) - timedelta(hours=13)
    hi = datetime.fromtimestamp(max(v["close"] for v in data.values()), timezone.utc)
    px = yahoo(product, lo, hi, "1m") if product.startswith("^") else coinbase_1m(product, lo, hi)
    if len(px) < 3000:
        return f"# {series}\n\nPrices unavailable ({len(px)}).\n", None
    times = [p[0] for p in px]
    lr = [0.0] + [math.log(px[i][1] / px[i - 1][1]) for i in range(1, len(px))]
    cum2 = [0.0]
    for x in lr:
        cum2.append(cum2[-1] + x * x)

    def spot(t):
        i = bisect_right(times, t) - 1
        return px[i][1] if i >= 0 and t - times[i] <= 60 else None

    def vol(t, w):
        i, j = bisect_right(times, t), bisect_right(times, t - w * 60)
        n = i - j
        return math.sqrt((cum2[i] - cum2[j]) / n / 60.0) if n >= w * 0.8 else None

    # Coinbase minus Kalshi's settlement index, from markets already settled
    gaps = []
    for v in data.values():
        s = spot(v["close"])
        if s and v.get("value"):
            gaps.append((v["close"], s - v["value"]))
    gaps.sort()
    gap_t = [g[0] for g in gaps]

    def gap(t):
        i = bisect_right(gap_t, t)
        recent = [g[1] for g in gaps[max(0, i - 96):i]]
        return st.median(recent) if len(recent) >= 10 else 0.0

    brier = defaultdict(lambda: [0.0, 0.0, 0])
    calib = defaultdict(list)
    prepared = {}
    for lag, M, W, si in itertools.product([0, 1], LEFT, WINDOWS, range(len(SCALES))):
        by = defaultdict(list)
        for v in data.values():
            t = v["close"] - M * 60
            q = quote(v["rows"], t)
            s, sg = spot(t - 60 * lag), vol(t - 60 * lag, W)
            if not q or not s or not sg:
                continue
            tau = max(M * 60 + 60 * lag - 40, 20)        # the final value is a 60-second average
            fair = norm_cdf(math.log((s - gap(t)) / float(v["strike"])) / (sg * SCALES[si] * math.sqrt(tau)))
            won = v["result"] == "yes"
            mid = (q[1] + q[2]) / 2
            by[week_of(v["close"])].append([("yes", q[2], mid, fair, won), ("no", 1 - q[1], 1 - mid, 1 - fair, not won)])
            if lag == 0 and W == 120 and SCALES[si] == 1.0:
                b = brier[M]
                b[0] += (fair - won) ** 2
                b[1] += (mid - won) ** 2
                b[2] += 1
                calib[M].append((mid, won))
        prepared[(lag, M, W, si)] = by

    weeks = sorted({wk for by in prepared.values() for wk in by})
    out = [f"# {series}: 15-minute up/down", "",
           f"{len(data)} settled markets, {weeks[0]} to {weeks[-1]}; {product} 1-minute prices from Coinbase.", "",
           "Accuracy (Brier score, lower is better): formula vs Kalshi's own price", "",
           "| minutes left | checks | formula | Kalshi |", "|---|---|---|---|"]
    out += [f"| {M} | {b[2]} | {b[0]/b[2]:.4f} | {b[1]/b[2]:.4f} |" for M, b in sorted(brier.items(), reverse=True) if b[2]]
    out += ["", "Is Kalshi's price honest? (5 minutes left: price bucket, markets, avg price, how often YES won)", "",
            "| bucket | n | avg price | YES won |", "|---|---|---|---|"]
    out += [f"| {k/10:.1f}-{(k+1)/10:.1f} | {n} | {p:.3f} | {h:.3f} |" for k, n, p, h in calibration(calib.get(5, []))]
    verdicts = {}
    for lag in (0, 1):
        results = {}
        for (lg, M, W, si), by in prepared.items():
            if lg != lag:
                continue
            for w, e, side in itertools.product(WEIGHTS, EDGES, SIDES):
                res = defaultdict(list)
                for wk, lists in by.items():
                    for o in lists:
                        tr = best_trade(o, w, e, side)
                        if tr:
                            res[wk].append(tr)
                results[(M, W, si, w, e, side)] = res

        def describe(p):
            M, W, si, w, e, side = p
            return (f"{M} min left, vol from last {W} min x{SCALES[si]}, formula weight {w}, "
                    f"min edge {e}, buys {side}")
        title = ("Formula, same-minute prices" if lag == 0 else
                 "Formula, Coinbase price 1 minute old (handicap)")
        text, ok = report(f"{series}: {title}", results, weeks, describe, [], warmup=2, unit="weeks")
        out += ["", text.replace("# ", "## ", 1)]
        verdicts[f"lag{lag}"] = ok

    # market-only: buy the YES or NO side whose ask sits in a band, no formula
    results = {}
    for M, (a, b) in itertools.product(LEFT, BANDS):
        res = defaultdict(list)
        for v in data.values():
            q = quote(v["rows"], v["close"] - M * 60)
            if not q:
                continue
            won = v["result"] == "yes"
            for price, w in ((q[2], won), (1 - q[1], not won)):
                if a <= price < b:
                    c = cost_of(price)
                    res[week_of(v["close"])].append(((1.0 if w else 0.0) - c, c))
                    break
        results[(M, a, b)] = res
    text, ok = report(f"{series}: market-only (buy a side in a price band)", results, weeks,
                      lambda p: f"{p[0]} min left, buy the side priced {p[1]:.2f}-{p[2]:.2f}", [],
                      warmup=2, unit="weeks")
    out += ["", text.replace("# ", "## ", 1)]
    verdicts["market"] = ok
    return "\n".join(out), verdicts


def main():
    names = sys.argv[1:] or [p for p in PAIRS if not p.startswith("KXINX")]
    sections, summary = [], ["# 15-minute crypto: summary", "", "| market | formula | formula with handicap | market-only |",
                             "|---|---|---|---|"]
    for s in names:
        text, v = analyse(s, PAIRS[s])
        sections.append(text)
        if v:
            f = lambda x: "PASS" if x else "FAIL"  # noqa: E731
            summary.append(f"| {s} | {f(v['lag0'])} | {f(v['lag1'])} | {f(v['market'])} |")
    doc = "\n".join(summary) + "\n\n" + "\n\n".join(sections)
    open(os.environ.get("OUT_MD", "state/research_crypto_15m.md"), "w").write(doc)
    print(doc[:10000])


if __name__ == "__main__":
    main()
