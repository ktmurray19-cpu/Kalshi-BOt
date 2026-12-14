"""Two Kalshi markets, one answer.

The hourly ladder (KXBTCD: "Bitcoin above $K at 3pm?", dozens of strikes) and the 15-minute
market that ends at the same moment (KXBTC15M: "up from the target?") settle on the very same
number (checked: 1,292 of 1,292 hours identical). So the ladder's prices imply a fair price for
the 15-minute market, with no outside data and no forecasting.

At each check minute (same Kalshi minute for both, no stale quotes):
  - take every ladder strike in play, fit probit(price) = a - b*K (a smooth S-curve through them)
  - implied chance the end value >= target T  =  N(a - b*T)
  - trade the 15-minute market when it is cheaper than the ladder says, after fees
Walk-forward by week. Writes state/research_crypto_cross.md.
"""
import gzip
import itertools
import json
import math
import os
import sys
from collections import defaultdict
from statistics import NormalDist

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from research.common import best_trade, report  # noqa: E402
from research.crypto_hourly import week_of  # noqa: E402

N = NormalDist()
LEFT = [13, 10, 8, 6, 4, 3, 2]
WEIGHTS = [1.0, 0.75, 0.5]
EDGES = [0.01, 0.02, 0.03, 0.05]
SIDES = ["both", "yes", "no"]
PAIRS = {"BTC": ("KXBTCD", "KXBTC15M"), "ETH": ("KXETHD", "KXETH15M")}


def at(rows, t):
    for r in rows:
        if r[0] == t:
            return r if 0 <= r[1] < r[2] <= 1 else None
        if r[0] > t:
            return None
    return None


def ladder_prob(strikes, t, target):
    """Weighted least squares of probit(mid) on strike; returns (p, n_points) or None."""
    pts = []
    for k, st in strikes.items():
        r = at(st["rows"], t)
        if not r or r[2] - r[1] > 0.05:
            continue
        mid = (r[1] + r[2]) / 2
        if 0.02 < mid < 0.98:
            pts.append((float(k), N.inv_cdf(mid), mid * (1 - mid)))
    if len(pts) < 3:
        return None
    ks = [p[0] for p in pts]
    if not (min(ks) <= target <= max(ks)):          # only interpolate, never extrapolate
        return None
    sw = sum(p[2] for p in pts)
    mk = sum(p[0] * p[2] for p in pts) / sw
    my = sum(p[1] * p[2] for p in pts) / sw
    sxx = sum(p[2] * (p[0] - mk) ** 2 for p in pts)
    if sxx <= 0:
        return None
    slope = sum(p[2] * (p[0] - mk) * (p[1] - my) for p in pts) / sxx
    if slope >= 0:                                    # higher strike must be less likely
        return None
    return N.cdf(my + slope * (target - mk)), len(pts)


def analyse(name, hourly, quarter):
    hp = f"data/markets/{hourly}_1m_full.json.gz"
    qp = f"data/markets/{quarter}_15m.json.gz"
    if not (os.path.exists(hp) and os.path.exists(qp)):
        return f"# {name}\n\nMissing data ({hp} or {qp}).\n", None
    H = {v["close"]: v for v in json.load(gzip.open(hp, "rt")).values()}
    Q = json.load(gzip.open(qp, "rt"))
    by = defaultdict(lambda: defaultdict(list))
    brier = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
    gaps = defaultdict(list)
    matched = 0
    for v in Q.values():
        h = H.get(v["close"])
        if not h or not v.get("strike"):
            continue
        matched += 1
        won = v["result"] == "yes"
        for M in LEFT:
            t = v["close"] - 60 * M
            q = at(v["rows"], t)
            lp = ladder_prob(h["strikes"], t, float(v["strike"]))
            if not q or not lp:
                continue
            p = lp[0]
            mid = (q[1] + q[2]) / 2
            by[M][week_of(v["close"])].append([("yes", q[2], mid, p, won), ("no", 1 - q[1], 1 - mid, 1 - p, not won)])
            b = brier[M]
            b[0] += (p - won) ** 2
            b[1] += (mid - won) ** 2
            b[2] += ((p + mid) / 2 - won) ** 2
            b[3] += 1
            gaps[M].append(p - mid)
    results = {}
    for M, w, e, side in itertools.product(LEFT, WEIGHTS, EDGES, SIDES):
        res = defaultdict(list)
        for wk, lists in by[M].items():
            for o in lists:
                tr = best_trade(o, w, e, side)
                if tr:
                    res[wk].append(tr)
        results[(M, w, e, side)] = res
    weeks = sorted({wk for d in by.values() for wk in d})
    notes = [f"{matched} 15-minute markets matched to an hourly ladder ending at the same moment.", "",
             "Accuracy (Brier, lower is better): ladder-implied price vs the 15-minute market's own price", "",
             "| minutes left | checks | ladder | 15-min market | average of both | typical gap (cents) |",
             "|---|---|---|---|---|---|"]
    for M in LEFT:
        b = brier[M]
        if b[3]:
            g = sorted(abs(x) for x in gaps[M])
            notes.append(f"| {M} | {b[3]} | {b[0]/b[3]:.4f} | {b[1]/b[3]:.4f} | {b[2]/b[3]:.4f} | {100*g[len(g)//2]:.1f} |")

    def describe(p):
        M, w, e, side = p
        return f"{M} min left, ladder weight {w}, min edge {e}, buys {side}"
    text, ok = report(f"{name}: hourly ladder vs 15-minute market", results, weeks, describe, notes,
                      warmup=2, unit="weeks")
    return text, ok


def main():
    out, summ = [], ["# Cross-market check: summary", "", "| coin | verdict |", "|---|---|"]
    for name, (h, q) in PAIRS.items():
        text, ok = analyse(name, h, q)
        out.append(text)
        if ok is not None:
            summ.append(f"| {name} | {'PASS' if ok else 'FAIL'} |")
    doc = "\n".join(summ) + "\n\n" + "\n\n".join(out)
    open("state/research_crypto_cross.md", "w").write(doc)
    print(doc[:8000])


if __name__ == "__main__":
    main()
