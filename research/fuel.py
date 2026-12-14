"""AAA gas and diesel daily markets: 'Will the national average be above $X tomorrow?'

When these markets trade, today's AAA average is already published, so the question is
tomorrow's change. Pump prices move slowly and follow wholesale prices with a lag, so the
model predicts tomorrow's change from:
  - the last few days of AAA changes (momentum), taken from Kalshi's own settlement values
  - the wholesale price change 8-15 days ago (FRED: NY Harbor spot), which pumps pass through late
fitted only on earlier days (rolling 150-day regression), with the error spread from the same fit.
Writes state/research_fuel.md.
"""
import csv
import io
import itertools
import math
import os
import sys
import time
from collections import defaultdict
from datetime import date, timedelta

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from research.common import best_trade, book_at, load, norm_cdf, report, ts  # noqa: E402
from weather import event_date  # noqa: E402

HOURS = [15, 12, 9, 6, 3]
SIG_SCALE = [0.75, 1.0, 1.5]
WEIGHTS = [1.0, 0.75, 0.5]
EDGES = [0.02, 0.04, 0.07, 0.1]
SIDES = ["both", "yes", "no"]
SERIES = {"KXAAAGASD": "DGASNYH", "KXDIESELD": "DDFUELNYH"}
WINDOW = 150


def fred(sid):
    for i in range(5):
        try:
            r = requests.get("https://fred.stlouisfed.org/graph/fredgraph.csv", params={"id": sid},
                             headers={"User-Agent": "research"}, timeout=60)
            if r.ok:
                out = {}
                for row in csv.reader(io.StringIO(r.text)):
                    try:
                        out[date.fromisoformat(row[0])] = float(row[1])
                    except (ValueError, IndexError):
                        pass
                return out
        except requests.RequestException:
            pass
        time.sleep(5 * (i + 1))
    return {}


def last_on_or_before(series, d, max_back=7):
    for k in range(max_back + 1):
        v = series.get(d - timedelta(days=k))
        if v is not None:
            return v
    return None


def solve(X, y, ridge=1e-6):
    """Least squares via normal equations (tiny feature count)."""
    n = len(X[0])
    A = [[sum(r[i] * r[j] for r in X) + (ridge if i == j else 0) for j in range(n)] for i in range(n)]
    b = [sum(r[i] * t for r, t in zip(X, y)) for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(A[k][i]))
        A[i], A[p] = A[p], A[i]
        b[i], b[p] = b[p], b[i]
        if abs(A[i][i]) < 1e-12:
            return None
        for k in range(i + 1, n):
            f = A[k][i] / A[i][i]
            for j in range(i, n):
                A[k][j] -= f * A[i][j]
            b[k] -= f * b[i]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (b[i] - sum(A[i][j] * x[j] for j in range(i + 1, n))) / A[i][i]
    return x


def features(aaa, whole, d):
    """Inputs known when trading on day d-1 for the value on day d."""
    p = [aaa.get(d - timedelta(days=k)) for k in range(1, 9)]
    if any(v is None for v in p[:8]):
        return None
    ch = [p[k] - p[k + 1] for k in range(7)]
    f = [1.0, ch[0], sum(ch[:3]) / 3, sum(ch) / 7]
    if whole:
        a = last_on_or_before(whole, d - timedelta(days=8))
        b = last_on_or_before(whole, d - timedelta(days=15))
        f.append((a - b) if a is not None and b is not None else 0.0)
    return f, p[0]


def main():
    sections = []
    for series, fred_id in SERIES.items():
        data = load(series)
        if not data:
            sections.append(f"# {series}\n\nNo Kalshi history downloaded yet.\n")
            continue
        aaa = {}
        for ev, d in data.items():
            day = event_date(ev)
            vals = [m["value"] for m in d["markets"] if m.get("value") is not None]
            if day and vals:
                aaa[day] = vals[0]
        whole = fred(fred_id)
        days = sorted(aaa)
        pred = {}
        for d in days:
            hist = [x for x in days if d - timedelta(days=WINDOW) <= x < d]
            X, y = [], []
            for x in hist:
                fx = features(aaa, whole, x)
                if fx:
                    X.append(fx[0])
                    y.append(aaa[x] - fx[1])
            f = features(aaa, whole, d)
            if len(X) < 40 or not f:
                continue
            beta = solve(X, y)
            if not beta:
                continue
            resid = [t - sum(a * b for a, b in zip(r, beta)) for r, t in zip(X, y)]
            sd = math.sqrt(sum(e * e for e in resid) / max(len(resid) - len(beta), 1))
            pred[d] = (f[1] + sum(a * b for a, b in zip(f[0], beta)), max(sd, 0.0005))

        # accuracy: model vs naive "no change"
        errs = [(aaa[d] - pred[d][0], aaa[d] - features(aaa, whole, d)[1]) for d in pred]
        rm = lambda e: math.sqrt(sum(x * x for x in e) / len(e)) if e else float("nan")

        opts = defaultdict(list)
        for ev, d in data.items():
            day = event_date(ev)
            if day not in pred:
                continue
            mu, sd = pred[day]
            ms = [m for m in d["markets"] if m.get("floor") is not None]
            close = max(ts(m["close_time"]) for m in ms) if ms else None
            if not close:
                continue
            for h in HOURS:
                cut = close - h * 3600
                rows = []
                for m in ms:
                    c = book_at(d["candles"].get(m["ticker"]), cut)
                    if not c:
                        continue
                    k = float(m["floor"])
                    qs = [1 - norm_cdf((k - mu) / (sd * s)) for s in SIG_SCALE]
                    rows.append((c[1], c[2], m["result"] == "yes", qs))
                if rows:
                    opts[(h, day.strftime("%Y-%m"))].append(rows)
        months = sorted({m for _, m in opts})
        results = {}
        for h, si, w, e, side in itertools.product(HOURS, range(len(SIG_SCALE)), WEIGHTS, EDGES, SIDES):
            by = defaultdict(list)
            for mo in months:
                for rows in opts.get((h, mo), []):
                    o = []
                    for bid, ask, won, qs in rows:
                        mid = (bid + ask) / 2
                        o += [("yes", ask, mid, qs[si], won), ("no", 1 - bid, 1 - mid, 1 - qs[si], not won)]
                    t = best_trade(o, w, e, side)
                    if t:
                        by[mo].append(t)
            results[(h, si, w, e, side)] = by

        def describe(p):
            h, si, w, e, side = p
            return f"{h}h before close, error spread x{SIG_SCALE[si]}, formula weight {w}, min edge {e}, buys {side}"

        notes = [f"{len(aaa)} days of official prices from Kalshi settlements; wholesale series {fred_id} "
                 f"({'loaded' if whole else 'NOT available, momentum only'}).",
                 f"Next-day forecast error: model {rm([a for a, _ in errs])*100:.2f}¢ vs 'no change' "
                 f"{rm([b for _, b in errs])*100:.2f}¢ over {len(errs)} days.",
                 "One trade per day (the biggest edge). Each month traded with settings chosen on earlier months."]
        text, _ = report(f"{series}: national average above $X", results, months, describe, notes, warmup=3)
        sections.append(text)
    os.makedirs("state", exist_ok=True)
    open("state/research_fuel.md", "w").write("\n".join(sections))
    print("\n".join(sections)[:6000])


if __name__ == "__main__":
    main()
