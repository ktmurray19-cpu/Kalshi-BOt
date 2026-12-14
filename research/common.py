"""Shared pieces for researching new Kalshi markets: load history, read the book at a time,
walk-forward test with the same pass/fail goal as the weather search."""
import datetime as dt
import gzip
import json
import math
import os
import statistics as st
from collections import defaultdict

import config
from model import taker_fee

DATA = "data/markets"
GOAL_ROI, GOAL_N, GOAL_MONTH_SHARE, GOAL_T = 0.03, 300, 2 / 3, 2.0   # t >= 2: unlikely to be luck
COUNT = 4


def ts(s):
    return int(dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())


def load(series):
    path = f"{DATA}/{series}.json.gz"
    return json.load(gzip.open(path, "rt")) if os.path.exists(path) else {}


def book_at(rows, cut, max_age=2 * 3600):
    """Last hourly candle at or before `cut` with both sides quoted."""
    best = None
    for c in rows or []:
        if cut - max_age < c[0] <= cut and c[1] is not None and c[2] is not None and 0 <= c[1] < c[2] <= 1:
            best = c
    return best


def cost_of(price):
    return price + taker_fee(price, COUNT) / COUNT


def best_trade(options, w, min_edge, side="both"):
    """options: [(side, price, market_mid_for_that_side, q_model_for_that_side, won)].
    Blend model with market, keep the biggest edge inside the window. Returns (pnl, cost) or None."""
    best = None
    for sd, price, mid, q, won in options:
        if side != "both" and sd != side:
            continue
        if not (config.PRICE_MIN <= price <= config.PRICE_MAX):
            continue
        qq = w * q + (1 - w) * mid
        edge = qq - price - config.FEE_RATE * price * (1 - price)
        if min_edge <= edge <= config.MAX_EDGE and (best is None or edge > best[0]):
            best = (edge, price, won)
    if not best:
        return None
    c = cost_of(best[1])
    return ((1.0 if best[2] else 0.0) - c, c)


def score(trades):
    p = [t[0] for t in trades]
    if len(p) < 2:
        return -1e9
    sd = st.pstdev(p) or 1e-9
    return (sum(p) / len(p)) / sd * math.sqrt(len(p))


def walk_forward(results, months, warmup=2, min_train=40):
    log = []
    for i, m in enumerate(months):
        if i < warmup:
            continue
        best, bs = None, -1e9
        for p, by in results.items():
            tr = [x for mm in months[:i] for x in by.get(mm, [])]
            if len(tr) < min_train or sum(t[0] for t in tr) <= 0:
                continue
            s = score(tr)
            if s > bs:
                best, bs = p, s
        test = results[best].get(m, []) if best else []
        log.append((m, best, test))
    return log


def report(title, results, months, describe, notes, warmup=2, unit="months"):
    log = walk_forward(results, months, warmup)
    trades = [t for _, p, test in log for t in test]
    n = len(trades)
    pnl = sum(t[0] for t in trades)
    spent = sum(t[1] for t in trades) or 1e-9
    active = [(m, test) for m, p, test in log if test]
    up = sum(1 for _, test in active if sum(t[0] for t in test) > 0)
    passed = (n >= GOAL_N and pnl / spent >= GOAL_ROI and active and up / len(active) >= GOAL_MONTH_SHARE
              and score(trades) >= GOAL_T)
    L = [f"# {title}", ""] + notes + ["",
         f"**Verdict: {'PASS' if passed else 'FAIL'}.** Out-of-sample: {n} trades, return {pnl/spent:+.1%} after fees, "
         f"t = {score(trades):.1f}, {up} of {len(active)} {unit} profitable. "
         f"(Goal: >= {GOAL_N} trades, >= +{GOAL_ROI:.0%}, >= {GOAL_MONTH_SHARE:.0%} of {unit}, t >= {GOAL_T:.0f}.)", "",
         "| test period | settings chosen from earlier periods only | trades | P&L |", "|---|---|---|---|"]
    for m, p, test in log:
        L.append(f"| {m} | {describe(p) if p else 'nothing profitable yet'} | {len(test)} | {sum(t[0] for t in test):+.2f} |")
    rows = []
    for p, by in results.items():
        a = [x for v in by.values() for x in v]
        if len(a) >= 50:
            rows.append((score(a), p, len(a), sum(t[0] for t in a) / sum(t[1] for t in a)))
    rows.sort(key=lambda r: -r[0])
    L += ["", "Best settings over the whole period (in-sample, reference only):", "",
          "| settings | trades | return | t |", "|---|---|---|---|"]
    L += [f"| {describe(p)} | {n} | {r:+.1%} | {t:.1f} |" for t, p, n, r in rows[:8]]
    return "\n".join(L) + "\n", passed


def calibration(points, bins=10):
    """points: [(price, won)] -> rows (bucket, n, avg price, hit rate)."""
    b = defaultdict(list)
    for p, w in points:
        b[min(int(p * bins), bins - 1)].append((p, w))
    out = []
    for k in sorted(b):
        v = b[k]
        out.append((k, len(v), sum(p for p, _ in v) / len(v), sum(w for _, w in v) / len(v)))
    return out


def norm_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))
