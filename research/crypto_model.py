"""A learned model for the 15-minute crypto markets, graded only on weeks it never saw.

Inputs at each check minute (all known at that minute, nothing from the future):
  z_fast  distance from target in "standard moves", volatility from the last 30 minutes (EWMA)
  z_slow  same, volatility from the last 6 hours (EWMA) times this hour-of-day's usual activity
  z_iv    same, volatility from Deribit's options market (DVOL), if downloaded
  mom1    last 1-minute move / volatility,   mom5  last 5-minute move / volatility
  kalshi  Kalshi's own price, as log-odds
A logistic regression (fit on earlier weeks only) turns these into a chance of YES.
If the model is more accurate than Kalshi's price on unseen weeks, trade where it disagrees
by more than fees. Spot = Coinbase (averaged with Bitstamp when available) minus the typical
gap to Kalshi's settlement index, learned from markets that already settled.
Runs locally from data/prices and data/markets. Writes state/research_crypto_model.md.
"""
import gzip
import itertools
import json
import math
import os
import sys
from bisect import bisect_right
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from research.common import best_trade, report  # noqa: E402
from research.crypto_hourly import week_of  # noqa: E402

LEFT = [13, 10, 7, 5, 3, 2]
EDGES = [0.01, 0.02, 0.03, 0.05]
SIDES = ["both", "yes", "no"]
COINS = {"KXBTC15M": ("BTC-USD", "btcusd", "BTC"), "KXETH15M": ("ETH-USD", "ethusd", "ETH"),
         "KXSOL15M": ("SOL-USD", None, None)}
P = "data/prices"


def load_px(name):
    path = f"{P}/{name}_1m.json.gz"
    return dict((int(t), float(c)) for t, c in json.load(gzip.open(path, "rt"))) if os.path.exists(path) else {}


class Series:
    """Minute closes with EWMA variance at each minute and hour-of-day activity factors."""

    def __init__(self, px):
        self.t = sorted(px)
        self.c = [px[t] for t in self.t]
        r2 = [0.0] + [math.log(self.c[i] / self.c[i - 1]) ** 2 if self.t[i] - self.t[i - 1] == 60 else 0.0
                      for i in range(1, len(self.t))]
        self.r2 = r2
        self.ew = {}
        for hl in (30, 360):
            a = 1 - 0.5 ** (1 / hl)
            v, out = r2[1] if len(r2) > 1 else 1e-8, []
            for x in r2:
                v = (1 - a) * v + a * x
                out.append(v)
            self.ew[hl] = out
        self.hour_sum = defaultdict(float)
        self.hour_n = defaultdict(int)
        self.cum = []                                         # running hour-of-day stats (no look-ahead)
        tot = defaultdict(float)
        cnt = defaultdict(int)
        for i, t in enumerate(self.t):
            h = (t // 3600) % 24
            tot[h] += r2[i]
            cnt[h] += 1
            if i % 1440 == 0:
                self.cum.append((t, dict(tot), dict(cnt)))

    def idx(self, t, max_age=60):
        i = bisect_right(self.t, t) - 1
        return i if i >= 0 and t - self.t[i] <= max_age else None

    def hour_factor(self, t):
        if not hasattr(self, "cum_t"):
            self.cum_t = [c[0] for c in self.cum]
        j = bisect_right(self.cum_t, t) - 1
        if j < 7:
            return 1.0
        _, tot, cnt = self.cum[j]
        h = (t // 3600) % 24
        allv = sum(tot.values()) / max(sum(cnt.values()), 1)
        hv = tot.get(h, 0) / max(cnt.get(h, 0), 1)
        return math.sqrt(hv / allv) if allv > 0 and hv > 0 else 1.0


def logit(p):
    p = min(max(p, 1e-4), 1 - 1e-4)
    return math.log(p / (1 - p))


def fit_logistic(X, y, l2=1.0, iters=25):
    X, y = np.asarray(X), np.asarray(y, dtype=float)
    w = np.zeros(X.shape[1])
    reg = l2 * np.eye(X.shape[1])
    reg[0, 0] = 0
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ w))
        g = X.T @ (p - y) + reg @ w
        Hm = (X * (p * (1 - p))[:, None]).T @ X + reg
        step = np.linalg.solve(Hm, g)
        w -= step
        if np.abs(step).max() < 1e-6:
            break
    return w


def ll(p, y):
    p = min(max(p, 1e-6), 1 - 1e-6)
    return -(math.log(p) if y else math.log(1 - p))


def analyse(series, cb, bs, dv):
    qp = f"data/markets/{series}_15m.json.gz"
    pxc = load_px(f"coinbase_{cb}")
    if not os.path.exists(qp) or len(pxc) < 5000:
        return f"# {series}\n\nMissing data.\n", None
    pxb = load_px(f"bitstamp_{bs}") if bs else {}
    if pxb:                                         # composite spot where both exchanges have the minute
        comp = {t: (c + pxb[t]) / 2 if t in pxb else c for t, c in pxc.items()}
    else:
        comp = pxc
    S = Series(comp)
    dvol = Series(load_px(f"deribit_dvol_{dv}")) if dv and load_px(f"deribit_dvol_{dv}") else None
    Q = [v for v in json.load(gzip.open(qp, "rt")).values() if v.get("strike") and v.get("rows")]
    Q.sort(key=lambda v: v["close"])
    gap_hist = []                                    # (close, coinbase - settle) known after each close
    for v in Q:
        i = S.idx(v["close"])
        if i is not None and v.get("value"):
            gap_hist.append((v["close"], S.c[i] - v["value"]))
    gap_t = [g[0] for g in gap_hist]

    def gap(t):
        j = bisect_right(gap_t, t)
        rec = sorted(g[1] for g in gap_hist[max(0, j - 96):j])
        return rec[len(rec) // 2] if len(rec) >= 10 else 0.0

    rows = defaultdict(list)          # M -> [(week, x, y, bid, ask)]
    for v in Q:
        y = 1 if v["result"] == "yes" else 0
        K = float(v["strike"])
        for M in LEFT:
            t = v["close"] - 60 * M
            q = next((r for r in v["rows"] if r[0] == t), None)
            i = S.idx(t)
            if not q or i is None or i < 400 or not (0 <= q[1] < q[2] <= 1):
                continue
            s = S.c[i] - gap(t)
            tau = max(M * 60 - 40, 20)
            sf = math.sqrt(S.ew[30][i] / 60)
            ss = math.sqrt(S.ew[360][i] / 60) * S.hour_factor(t)
            if sf <= 0 or ss <= 0:
                continue
            lk = math.log(s / K)
            z_iv = lk / (ss * math.sqrt(tau))
            if dvol:
                j = dvol.idx(t, 300)
                if j is not None:
                    z_iv = lk / (dvol.c[j] / 100 / math.sqrt(365 * 86400) * math.sqrt(tau))
            m1 = math.log(S.c[i] / S.c[i - 1]) / (sf * math.sqrt(60)) if S.t[i] - S.t[i - 1] == 60 else 0.0
            i5 = S.idx(t - 300)
            m5 = math.log(S.c[i] / S.c[i5]) / (sf * math.sqrt(300)) if i5 is not None else 0.0
            mid = (q[1] + q[2]) / 2
            x = [1.0, lk / (sf * math.sqrt(tau)), lk / (ss * math.sqrt(tau)), z_iv, m1, m5, logit(mid)]
            x = [max(min(a, 8), -8) for a in x]
            rows[M].append((week_of(v["close"]), x, y, q[1], q[2]))

    weeks = sorted({r[0] for rs in rows.values() for r in rs})
    by = {M: defaultdict(list) for M in LEFT}
    acc = defaultdict(lambda: [0.0, 0.0, 0])
    coefs = {}
    for M, rs in rows.items():
        for k, wk in enumerate(weeks):
            if k < 2:
                continue
            train = [r for r in rs if r[0] < wk]
            test = [r for r in rs if r[0] == wk]
            if len(train) < 300 or not test:
                continue
            w = fit_logistic([r[1] for r in train], [r[2] for r in train])
            coefs[M] = w
            for _, x, yy, bid, ask in test:
                p = float(1 / (1 + math.exp(-float(np.dot(w, x)))))
                mid = (bid + ask) / 2
                a = acc[M]
                a[0] += ll(p, yy)
                a[1] += ll(mid, yy)
                a[2] += 1
                by[M][wk].append([("yes", ask, mid, p, bool(yy)), ("no", 1 - bid, 1 - mid, 1 - p, not yy)])
    results = {}
    for M, e, side in itertools.product(LEFT, EDGES, SIDES):
        res = defaultdict(list)
        for wk, lists in by[M].items():
            for o in lists:
                tr = best_trade(o, 1.0, e, side)
                if tr:
                    res[wk].append(tr)
        results[(M, e, side)] = res
    names = ["const", "z_fast", "z_slow", "z_iv", "mom1", "mom5", "kalshi"]
    notes = [f"{len(Q)} markets; spot = Coinbase{' + Bitstamp' if pxb else ''}; "
             f"options volatility {'yes' if dvol else 'not available'}.", "",
             "Accuracy on weeks the model never saw (log-loss, lower is better): model vs Kalshi's price", "",
             "| minutes left | checks | model | Kalshi | model better by |", "|---|---|---|---|---|"]
    for M in LEFT:
        a = acc[M]
        if a[2]:
            notes.append(f"| {M} | {a[2]} | {a[0]/a[2]:.4f} | {a[1]/a[2]:.4f} | {100*(a[1]-a[0])/a[1]:+.1f}% |")
    notes += ["", "Latest learned weights (how much each input matters):", "",
              "| minutes left | " + " | ".join(names) + " |", "|---" * (len(names) + 1) + "|"]
    for M in LEFT:
        if M in coefs:
            notes.append(f"| {M} | " + " | ".join(f"{c:+.2f}" for c in coefs[M]) + " |")

    def describe(p):
        M, e, side = p
        return f"{M} min left, model edge >= {e}, buys {side}"
    text, ok = report(f"{series}: learned model", results, weeks, describe, notes, warmup=2, unit="weeks")
    return text, ok


def main():
    out, summ = [], ["# Learned crypto model: summary", "", "| market | verdict |", "|---|---|"]
    for s in (sys.argv[1:] or list(COINS)):
        text, ok = analyse(s, *COINS[s])
        out.append(text)
        if ok is not None:
            summ.append(f"| {s} | {'PASS' if ok else 'FAIL'} |")
    doc = "\n".join(summ) + "\n\n" + "\n\n".join(out)
    open("state/research_crypto_model.md", "w").write(doc)
    print(doc[:9000])


if __name__ == "__main__":
    main()
