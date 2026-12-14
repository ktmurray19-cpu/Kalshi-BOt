"""Walk-forward search for a strategy that clears the bar.

GOAL: a formula that earns >= +3% after fees and spread on >= 300 out-of-sample trades and is
profitable in at least 2 of every 3 out-of-sample months.

Walk-forward: for each month M (after a warm-up), choose the settings that did best on all months
before M, then trade month M with them. Only month-M results count. This is how the bot would
really live: it can only ever tune on the past.

Two families are searched:
  model:  the bot's own logic (weather-model forecast -> bracket probabilities -> blend with
          market -> edge threshold), over forecast spread, model weight, min edge, entry time
          and which side it may buy.
  market: price-only rules (buy YES or NO on brackets in a price band at a given entry time).
Writes state/optimize.md.
"""
import itertools
import math
import os
import statistics as st
from collections import defaultdict

import config
import model

GOAL_ROI, GOAL_N, GOAL_MONTH_SHARE = 0.03, 300, 2 / 3
WARMUP_MONTHS = 3
MIN_TRAIN_TRADES = 60
COUNT = 4
OUT = os.environ.get("OPT_OUT", "state/optimize.md")

SCALES = [0.4, 0.5, 0.6, 0.75, 0.9, 1.0, 1.25]
WEIGHTS = [0.25, 0.5, 0.75, 1.0]
EDGES = [0.02, 0.04, 0.06, 0.09, 0.12]
HOURS = [30, 24, 18, 12, 9, 6, 3]
SIDES = ["both", "yes", "no"]


def cost_of(price):
    return price + model.taker_fee(price, COUNT) / COUNT


def month_of(day):
    return day.strftime("%Y-%m")


# --- model family -----------------------------------------------------------------
def model_options(days):
    """Per (city-day, hour): every tradable side with its market data and model probability per scale."""
    import backtest_model as bm
    opts = defaultdict(list)   # (h) -> list of (month, daykey, options)
    for r in days:
        mu = r["fc"] + r["bias"]
        for h in HOURS:
            rows = bm.books(r, h)
            if len(rows) < 3:
                continue
            mkt = model.implied_mean(rows)
            if mkt is not None and abs(mkt - mu) > config.MAX_MODEL_MARKET_GAP:
                continue
            dists = [model.temp_distribution(mu, model.sigma_for(h) * s, None) for s in SCALES]
            sides = []
            for x in rows:
                qs = [model.bracket_prob(d, x["strike_type"], x["floor_strike"], x["cap_strike"]) for d in dists]
                if qs[0] is None:
                    continue
                for side, price, mid, won, q_side in (
                        ("yes", x["yes_ask"], x["mid"], x["yes"], qs),
                        ("no", 1 - x["yes_bid"], 1 - x["mid"], not x["yes"], [1 - q for q in qs])):
                    if config.PRICE_MIN <= price <= config.PRICE_MAX:
                        sides.append((side, price, mid, won, q_side, cost_of(price)))
            if sides:
                opts[h].append((month_of(r["day"]), (r["series"], r["day"]), sides))
    return opts


def model_trades(opts, params):
    """params = (scale_index, weight, min_edge, hour, side) -> {month: [pnl,...]}"""
    si, w, e, h, side = params
    out = defaultdict(list)
    for month, _, sides in opts.get(h, []):
        best = None
        for sd, price, mid, won, qs, cost in sides:
            if side != "both" and sd != side:
                continue
            q = w * qs[si] + (1 - w) * mid
            edge = q - price - config.FEE_RATE * price * (1 - price)
            if e <= edge <= config.MAX_EDGE and (best is None or edge > best[0]):
                best = (edge, won, cost)
        if best:
            out[month].append(((1.0 if best[1] else 0.0) - best[2], best[2]))
    return out


def model_grid():
    return list(itertools.product(range(len(SCALES)), WEIGHTS, EDGES, HOURS, SIDES))


def describe_model(p):
    si, w, e, h, side = p
    return f"spread x{SCALES[si]}, model weight {w}, min edge {e}, {h}h before close, buys {side}"


# --- market family ------------------------------------------------------------------
BANDS = [(0.02, 0.10), (0.10, 0.20), (0.20, 0.35), (0.35, 0.50), (0.50, 0.65),
         (0.65, 0.80), (0.80, 0.90), (0.90, 0.97), (0.97, 0.995)]


def market_rows():
    import backtest as bt
    from weather import event_date
    rows = bt.load()
    for r in rows:
        r["month"] = month_of(event_date(r["event"]))
    return rows


def market_trades(rows, params):
    side, h, band, kind = params
    lo, hi = band
    out = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0]))   # month -> city-day -> [pnl, cost]
    for r in rows:
        if r["h"] != h or r["kind"] != kind:
            continue
        price = r["ask"] if side == "yes" else 1 - r["bid"]
        if not lo <= price < hi:
            continue
        won = r["yes"] if side == "yes" else not r["yes"]
        c = cost_of(price)
        acc = out[r["month"]][(r["series"], r["day"])]
        acc[0] += (1.0 if won else 0.0) - c
        acc[1] += c
    return {m: [tuple(x) for x in v.values()] for m, v in out.items()}


def market_grid():
    import backtest as bt
    return list(itertools.product(["yes", "no"], bt.HORIZONS, BANDS, ["between", "tail"]))


def describe_market(p):
    side, h, band, kind = p
    return f"buy {side.upper()} on {kind} brackets priced {band[0]:.2f}-{band[1]:.2f}, {h}h before close"


# --- walk-forward ---------------------------------------------------------------------
def score(trades):
    pnls = [t[0] for t in trades]
    n = len(pnls)
    if n < 2:
        return -1e9
    m = sum(pnls) / n
    sd = st.pstdev(pnls) or 1e-9
    return m / sd * math.sqrt(n)            # t-statistic: rewards edge and sample size


def walk_forward(results, months):
    """results: {params: {month: [pnl]}}. Returns out-of-sample log."""
    log = []
    for i, m in enumerate(months):
        if i < WARMUP_MONTHS:
            continue
        train = months[:i]
        best, best_s = None, -1e9
        for p, by_m in results.items():
            tr = [x for mm in train for x in by_m.get(mm, [])]
            if len(tr) < MIN_TRAIN_TRADES or sum(t[0] for t in tr) <= 0:
                continue
            s = score(tr)
            if s > best_s:
                best, best_s = p, s
        test = results[best].get(m, []) if best else []
        log.append({"month": m, "params": best, "train_t": best_s, "n": len(test),
                    "pnl": sum(t[0] for t in test), "spent": sum(t[1] for t in test)})
    return log


def summarize(log, results):
    trades = []
    for e in log:
        if e["params"]:
            trades += results[e["params"]].get(e["month"], [])
    n = len(trades)
    if not n:
        return {"n": 0, "pnl": 0, "roi": 0, "t": 0, "months_up": 0, "months": 0}
    months = [e for e in log if e["params"] and e["n"]]
    up = sum(1 for e in months if e["pnl"] > 0)
    pnl, spent = sum(t[0] for t in trades), sum(t[1] for t in trades)
    return {"n": n, "pnl": pnl, "roi": pnl / spent, "t": score(trades), "months_up": up, "months": len(months)}


def full_period(results, top=10):
    rows = []
    for p, by_m in results.items():
        all_ = [x for v in by_m.values() for x in v]
        if len(all_) >= 100:
            roi = sum(t[0] for t in all_) / sum(t[1] for t in all_)
            rows.append((score(all_), p, len(all_), roi,
                         sum(1 for v in by_m.values() if sum(t[0] for t in v) > 0), len(by_m)))
    rows.sort(key=lambda r: -r[0])
    return rows[:top]


def section(name, results, describe, months):
    log = walk_forward(results, months)
    s = summarize(log, results)
    passed = (s["n"] >= GOAL_N and s["roi"] >= GOAL_ROI
              and s["months"] and s["months_up"] / s["months"] >= GOAL_MONTH_SHARE)
    L = [f"## {name}", "",
         f"Out-of-sample result: **{s['n']} trades, return {s['roi']:+.1%} after fees "
         f"(P&L {s['pnl']:+.2f} on 1-contract bets), t = {s['t']:.1f}, "
         f"{s['months_up']} of {s['months']} months profitable** -> "
         + ("**PASSES THE GOAL**" if passed else "does not pass the goal"), "",
         "| test month | settings chosen from earlier months only | trades | P&L |", "|---|---|---|---|"]
    for e in log:
        L.append(f"| {e['month']} | {describe(e['params']) if e['params'] else 'nothing profitable to choose'} | "
                 f"{e['n']} | {e['pnl']:+.2f} |")
    L += ["", "Best settings over the whole period (in-sample, for reference only):", "",
          "| settings | trades | return | t | months profitable |", "|---|---|---|---|---|"]
    for t, p, n, roi, up, tot in full_period(results):
        L.append(f"| {describe(p)} | {n} | {roi:+.1%} | {t:.1f} | {up}/{tot} |")
    return L + [""], passed, s


def main():
    L = ["# Walk-forward strategy search", "",
         f"Goal: >= +{GOAL_ROI:.0%} return after fees and spread, on >= {GOAL_N} out-of-sample trades, "
         f"profitable in >= {GOAL_MONTH_SHARE:.0%} of out-of-sample months.", "",
         "Each month is traded with settings picked using only the months before it.", ""]
    verdicts = []

    rows = market_rows()
    if rows:
        months = sorted({r["month"] for r in rows})
        res = {p: market_trades(rows, p) for p in market_grid()}
        sec, ok, s = section("Price-only rules", res, describe_market, months)
        L += sec
        verdicts.append(("price-only", ok, s))

    if os.path.exists(os.environ.get("FORECAST_FILE", "data/forecast_hist.json")):
        import backtest_model as bm
        days = bm.city_days()
        if days:
            bm.add_rolling_bias(days)
            opts = model_options(days)
            months = sorted({month_of(r["day"]) for r in days})
            res = {p: model_trades(opts, p) for p in model_grid()}
            sec, ok, s = section("The bot's forecast strategy", res, describe_model, months)
            L += sec
            verdicts.append(("forecast", ok, s))

    L.insert(5, "**Verdict:** " + "; ".join(
        f"{name}: {'PASS' if ok else 'fail'} ({s['n']} out-of-sample trades, {s['roi']:+.1%})"
        for name, ok, s in verdicts) + "\n")
    os.makedirs("state", exist_ok=True)
    open(OUT, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
