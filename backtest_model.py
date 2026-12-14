"""Backtest the bot's forecasting strategy over the past year, with no look-ahead.

Inputs: data/hist/*.json.gz (real hourly order books + official highs) and
data/forecast_hist.json (what weather models predicted one day ahead).

For each city-day and each entry time H hours before close it rebuilds what the bot would
have seen: model high = average of the day-ahead model forecasts (+ a station bias learned only
from earlier days), the bot's bracket probabilities, the market's book. Then it applies the bot's
rules (blend with market, edge window, one trade per city-day) and books the real outcome.
Writes state/backtest_model.md.
"""
import gzip
import json
import math
import os
import statistics as st
from collections import defaultdict

import config
import model
from weather import event_date

HORIZONS = [30, 24, 18, 12, 6]
WEIGHTS = [0.25, 0.5, 0.75, 1.0]
MIN_EDGES = [0.03, 0.05, 0.08, 0.12]
COUNT = 4
OUT = "state/backtest_model.md"


def ts(s):
    import datetime as dt
    return int(dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())


def book_at(cs, cut):
    best = None
    for c in cs:
        if cut - 2 * 3600 < c[0] <= cut and c[1] is not None and c[2] is not None:
            best = c
    return best


def city_days():
    fh = json.load(open(os.environ.get("FORECAST_FILE", "data/forecast_hist.json")))
    out = []
    for s, info in fh.items():
        path = f"data/hist/{s}.json.gz"
        if not os.path.exists(path):
            continue
        data = json.load(gzip.open(path, "rt"))
        for ev, d in data.items():
            day = event_date(ev)
            fc = info["days"].get(day.isoformat()) if day else None
            ms = d["markets"]
            vals = [m["value"] for m in ms if m.get("value") is not None]
            if not fc or len(fc) < 2 or not vals or not any(d["candles"].values()):
                continue
            out.append({"series": s, "station": info["station"], "event": ev, "day": day,
                        "fc": sum(fc.values()) / len(fc), "fc_models": fc, "actual": vals[0],
                        "markets": ms, "candles": d["candles"],
                        "close": max(ts(m["close_time"]) for m in ms)})
    out.sort(key=lambda r: r["day"])
    return out


def add_rolling_bias(days):
    """Station bias from strictly earlier days only (same shrinkage as learn.py)."""
    hist = defaultdict(list)
    for r in days:
        errs = hist[r["station"]]
        r["bias"] = max(-4.0, min(4.0, sum(errs) / (len(errs) + 5))) if errs else 0.0
        errs.append(r["actual"] - r["fc"])


def books(r, h):
    cut = r["close"] - h * 3600
    rows = []
    for m in r["markets"]:
        c = book_at(r["candles"].get(m["ticker"]) or [], cut)
        if not c:
            continue
        bid, ask = c[1], c[2]
        if not (0 <= bid < ask <= 1):
            continue
        rows.append({"m": m, "yes_bid": bid, "yes_ask": ask, "mid": (bid + ask) / 2,
                     "strike_type": m["strike_type"], "floor_strike": m["floor"], "cap_strike": m["cap"],
                     "yes": m["result"] == "yes"})
    return rows


def simulate(days, h, w, min_edge, use_bias=True, sigma_scale=1.0):
    per_day, spent, n, wins = {}, 0.0, 0, 0
    for r in days:
        rows = books(r, h)
        if len(rows) < 3:
            continue
        mu = r["fc"] + (r["bias"] if use_bias else 0.0)
        dist = model.temp_distribution(mu, model.sigma_for(h) * sigma_scale, None)
        mkt = model.implied_mean(rows)
        if mkt is not None and abs(mkt - mu) > config.MAX_MODEL_MARKET_GAP:
            continue
        best = None
        for x in rows:
            q_yes = model.bracket_prob(dist, x["strike_type"], x["floor_strike"], x["cap_strike"])
            if q_yes is None:
                continue
            for side, price, q_m, mid in (("yes", x["yes_ask"], q_yes, x["mid"]),
                                          ("no", 1 - x["yes_bid"], 1 - q_yes, 1 - x["mid"])):
                if not (config.PRICE_MIN <= price <= config.PRICE_MAX):
                    continue
                q = w * q_m + (1 - w) * mid
                edge = q - price - config.FEE_RATE * price * (1 - price)
                if min_edge <= edge <= config.MAX_EDGE and (best is None or edge > best[0]):
                    won = x["yes"] if side == "yes" else not x["yes"]
                    best = (edge, price, won)
        if best:
            edge, price, won = best
            cost = price + model.taker_fee(price, COUNT) / COUNT
            per_day[(r["series"], r["day"])] = (1.0 if won else 0.0) - cost
            spent += cost
            n += 1
            wins += won
    if n < 20:
        return None
    pnl = list(per_day.values())
    total = sum(pnl)
    sd = st.pstdev(pnl)
    t = (total / n) / (sd / math.sqrt(n)) if sd > 0 else 0
    keys = sorted(per_day, key=lambda k: k[1])
    half = keys[len(keys) // 2][1]
    first = sum(v for k, v in per_day.items() if k[1] < half)
    return {"h": h, "w": w, "e": min_edge, "n": n, "win": wins / n, "pnl": total, "roi": total / spent,
            "t": t, "first": first, "second": total - first}


def accuracy(days, h):
    em, ek, eb, z = [], [], [], []
    for r in days:
        rows = books(r, h)
        mkt = model.implied_mean(rows) if rows else None
        if mkt is None:
            continue
        em.append(r["actual"] - r["fc"])
        eb.append(r["actual"] - r["fc"] - r["bias"])
        ek.append(r["actual"] - mkt)
        z.append((r["actual"] - r["fc"] - r["bias"]) / model.sigma_for(h))
    if len(em) < 20:
        return None
    rmse = lambda e: math.sqrt(sum(x * x for x in e) / len(e))
    return len(em), rmse(em), rmse(eb), rmse(ek), st.mean(em), st.pstdev(z)


def main():
    days = city_days()
    if not days:
        print("no overlapping data; run collect.py and forecast_hist.py first")
        return
    add_rolling_bias(days)
    L = ["# Backtest: the bot's forecast strategy on past markets", "",
         f"{len(days)} city-days, {len({r['series'] for r in days})} cities, {days[0]['day']} to {days[-1]['day']}. "
         f"Forecast = average of day-ahead runs of {', '.join(sorted({m for r in days for m in r['fc_models']}))}, "
         "plus a station bias learned only from earlier days. Real books, fees at 4 contracts, one trade per city-day.", "",
         "## Who forecasts the high better: models or the market?", "",
         "| hours before close | city-days | model RMSE | model+bias RMSE | market RMSE | model mean error | z spread (1.0 = sigma right) |",
         "|---|---|---|---|---|---|---|"]
    for h in HORIZONS:
        a = accuracy(days, h)
        if a:
            n, m, b, k, bias, z = a
            L.append(f"| {h} | {n} | {m:.2f}°F | {b:.2f}°F | {k:.2f}°F | {bias:+.2f}°F | {z:.2f} |")
    res = []
    for h in HORIZONS:
        for w in WEIGHTS:
            for e in MIN_EDGES:
                r = simulate(days, h, w, e)
                if r:
                    res.append(r)
    res.sort(key=lambda r: -r["t"])
    L += ["", "## Strategy results (bot rules, varying entry time, model weight, minimum edge)", "",
          "Current live settings: weight 0.5, min edge 0.05, entries anywhere from 36h to 0.5h before close.", "",
          "| hours before close | model weight | min edge | trades | win rate | P&L (per 1 contract each) | ROI | t | 1st half | 2nd half |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        L.append(f"| {r['h']} | {r['w']} | {r['e']} | {r['n']} | {r['win']:.0%} | {r['pnl']:+.2f} | {r['roi']:+.1%} | "
                 f"{r['t']:.1f} | {r['first']:+.2f} | {r['second']:+.2f} |")
    open(OUT, "w").write("\n".join(L) + "\n")
    print("\n".join(L[:20]))


if __name__ == "__main__":
    main()
