"""Backtest simple, formulaic rules on settled Kalshi daily-high markets.

Reads data/hist/*.json.gz (from collect.py) and writes state/backtest.md.

For every market we take the order book H hours before close (hourly candle closes),
then ask: if a rule had bought YES at the ask (or NO at 1 - bid), what did it earn after fees?
Brackets on the same city-day are correlated, so significance is measured across city-days,
and every rule must also be profitable in both halves of the date range to count.
"""
import glob
import gzip
import json
import math
import os
import statistics as st
from collections import defaultdict

from model import taker_fee

HORIZONS = [1, 3, 6, 9, 12, 18, 24, 30]
BANDS = [(0.02, 0.10), (0.10, 0.20), (0.20, 0.35), (0.35, 0.50), (0.50, 0.65),
         (0.65, 0.80), (0.80, 0.90), (0.90, 0.97), (0.97, 0.995)]
COUNT = 4            # typical order size; fees round up per order
MAX_SPREAD = 0.10    # skip books too wide to trade
OUT = "state/backtest.md"


def ts(s):
    import datetime as dt
    return int(dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())


def load():
    """Yield one row per (market, horizon): the tradable book H hours before close."""
    rows = []
    for path in sorted(glob.glob("data/hist/*.json.gz")):
        series = os.path.basename(path).split(".")[0]
        data = json.load(gzip.open(path, "rt"))
        for ev, d in data.items():
            for m in d["markets"]:
                cs = d["candles"].get(m["ticker"]) or []
                if not cs:
                    continue
                close = ts(m["close_time"])
                for h in HORIZONS:
                    cut = close - h * 3600
                    best = None
                    for c in cs:
                        if c[0] <= cut and c[0] > cut - 2 * 3600 and c[1] is not None and c[2] is not None:
                            best = c
                    if not best:
                        continue
                    bid, ask = best[1], best[2]
                    if not (0 < ask <= 1 and 0 <= bid < ask) or ask - bid > MAX_SPREAD:
                        continue
                    rows.append({
                        "series": series, "event": ev, "day": ev.split("-")[-1], "h": h,
                        "kind": "between" if m["strike_type"] == "between" else "tail",
                        "bid": bid, "ask": ask, "mid": (bid + ask) / 2, "yes": m["result"] == "yes",
                    })
    return rows


def trade(r, side):
    """Per-contract cost (incl. fee) and payout for buying `side` from this book."""
    price = r["ask"] if side == "yes" else 1 - r["bid"]
    fee = taker_fee(price, COUNT) / COUNT
    won = r["yes"] if side == "yes" else not r["yes"]
    return price + fee, (1.0 if won else 0.0), price


def evaluate(rows, side, h, band, kind):
    lo, hi = band
    per_day = defaultdict(float)
    spent = n = 0
    for r in rows:
        if r["h"] != h or r["kind"] != kind:
            continue
        cost, pay, price = trade(r, side)
        if not (lo <= price < hi):
            continue
        per_day[(r["series"], r["day"])] += pay - cost
        spent += cost
        n += 1
    if n < 30:
        return None
    pnl = list(per_day.values())
    days = sorted(per_day)
    total = sum(pnl)
    sd = st.pstdev(pnl) if len(pnl) > 1 else 0
    t = (total / len(pnl)) / (sd / math.sqrt(len(pnl))) if sd > 0 else 0
    # split by date: first half vs second half of the calendar
    dates = sorted({d for _, d in days}, key=day_key)
    mid = dates[len(dates) // 2] if dates else None
    first = sum(v for (s, d), v in per_day.items() if day_key(d) < day_key(mid))
    second = total - first
    return {"side": side, "h": h, "band": band, "kind": kind, "n": n, "days": len(pnl),
            "pnl": total, "roi": total / spent if spent else 0, "t": t, "first": first, "second": second}


MONTHS = {m: i for i, m in enumerate(["JAN", "FEB", "MAR", "APR", "MAY", "JUN",
                                      "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"])}


def day_key(d):
    # event date suffix like 26DEC13
    try:
        return (int(d[:2]), MONTHS[d[2:5]], int(d[5:]))
    except (KeyError, ValueError, TypeError):
        return (0, 0, 0)


def calibration(rows):
    out = []
    for h in HORIZONS:
        buckets = defaultdict(list)
        for r in rows:
            if r["h"] == h:
                buckets[min(int(r["mid"] * 10), 9)].append(r)
        for b in range(10):
            rs = buckets.get(b) or []
            if len(rs) < 30:
                continue
            out.append((h, b, len(rs), sum(r["mid"] for r in rs) / len(rs), sum(r["yes"] for r in rs) / len(rs)))
    return out


def main():
    rows = load()
    if not rows:
        print("no data in data/hist; run collect.py first")
        return
    days = sorted({r["day"] for r in rows}, key=day_key)
    results = []
    for side in ("yes", "no"):
        for h in HORIZONS:
            for band in BANDS:
                for kind in ("between", "tail"):
                    res = evaluate(rows, side, h, band, kind)
                    if res:
                        results.append(res)
    good = [r for r in results if r["t"] >= 2.5 and r["first"] > 0 and r["second"] > 0 and r["roi"] > 0.03]
    good.sort(key=lambda r: -r["t"])
    results.sort(key=lambda r: -r["t"])

    L = ["# Backtest: settled Kalshi daily-high markets", "",
         f"Data: {len({r['event'] for r in rows})} city-days, {len({r['series'] for r in rows})} cities, "
         f"{days[0]} to {days[-1]}. Prices are real hourly books; fees included at {COUNT} contracts/order; "
         f"books wider than {MAX_SPREAD:.2f} skipped.", "",
         "A rule counts as an edge only if t >= 2.5 across city-days, ROI > 3%, and it made money in both halves of the date range.", "",
         f"## Rules that pass ({len(good)} of {len(results)} tested)", "",
         "| buy | hours before close | price paid | bracket | trades | city-days | P&L per $1 contracts | ROI | t | 1st half | 2nd half |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    fmt = lambda r: (f"| {r['side'].upper()} | {r['h']} | {r['band'][0]:.2f}-{r['band'][1]:.2f} | {r['kind']} | {r['n']} | "
                     f"{r['days']} | {r['pnl']:+.2f} | {r['roi']:+.1%} | {r['t']:.1f} | {r['first']:+.2f} | {r['second']:+.2f} |")
    L += [fmt(r) for r in good[:40]] or ["| none | | | | | | | | | | |"]
    L += ["", "## Strongest 15 rules before the robustness filter", "",
          "| buy | hours before close | price paid | bracket | trades | city-days | P&L | ROI | t | 1st half | 2nd half |",
          "|---|---|---|---|---|---|---|---|---|---|---|"] + [fmt(r) for r in results[:15]]
    L += ["", "## Worst 10 rules (what to avoid)", "",
          "| buy | hours before close | price paid | bracket | trades | city-days | P&L | ROI | t | 1st half | 2nd half |",
          "|---|---|---|---|---|---|---|---|---|---|---|"] + [fmt(r) for r in results[-10:]]
    L += ["", "## Market calibration (mid price vs how often YES happened)", "",
          "| hours before close | price bucket | markets | avg price | YES rate | gap |", "|---|---|---|---|---|---|"]
    for h, b, n, p, y in calibration(rows):
        L.append(f"| {h} | {b*10}-{b*10+10}¢ | {n} | {p:.3f} | {y:.3f} | {y-p:+.3f} |")
    os.makedirs("state", exist_ok=True)
    open(OUT, "w").write("\n".join(L) + "\n")
    print("\n".join(L[:12 + min(len(good), 40)]))


if __name__ == "__main__":
    main()
