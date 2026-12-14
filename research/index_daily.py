"""Daily S&P 500 and Nasdaq-100 markets (where will the index close at 4pm ET?) vs a fair-value formula.

At a check time H hours before the close:
  Kalshi quote = the hourly candle ending exactly at that time (no stale quotes)
  index level  = Yahoo hourly bar that ENDED at or before that time. Stock-index hourly bars end
                 at :30, so the formula's index level is 30 minutes OLDER than Kalshi's quote:
                 a handicap that can only make the formula look worse, never better.
  volatility   = VIX (VXN for Nasdaq) at the same moment, times a scale
  fair         = chance the close lands in the bracket / above / below the strike (lognormal)
One trade per event per setting, walk-forward by week. Also: is Kalshi's price honest by
price level, and do simple market-only rules work? Writes state/research_index.md.
"""
import itertools
import math
import os
import sys
import time
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from urllib.parse import quote

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from research.common import best_trade, book_at, calibration, cost_of, load, norm_cdf, report, ts  # noqa: E402
from research.crypto_hourly import week_of  # noqa: E402

PAIRS = {"KXINX": ("^GSPC", "^VIX"), "KXNASDAQ100": ("^NDX", "^VXN")}
HOURS = [1, 2, 3, 4, 5]
SCALES = [0.6, 0.75, 0.9, 1.1]
WEIGHTS = [1.0, 0.75, 0.5]
EDGES = [0.02, 0.03, 0.05, 0.08]
SIDES = ["both", "yes", "no"]
BANDS = [(0.05, 0.15), (0.15, 0.3), (0.3, 0.45), (0.55, 0.7), (0.7, 0.85), (0.85, 0.95)]
TRADING_SEC_PER_YEAR = 252 * 6.5 * 3600
BAR = {"1h": 3600, "1m": 60}
CHUNK_DAYS = {"1h": 180, "1m": 7}


def yahoo(symbol, start, end, interval="1h"):
    """Closes keyed by each bar's END time: sorted [(unix, close)]."""
    out = {}
    if interval == "1m":
        start = max(start, datetime.now(timezone.utc) - timedelta(days=29))
    t = start
    while t < end:
        stop = min(t + timedelta(days=CHUNK_DAYS[interval]), end)
        for i in range(6):
            host = ("query1", "query2")[i % 2]
            try:
                r = requests.get(f"https://{host}.finance.yahoo.com/v8/finance/chart/{quote(symbol)}",
                                 params={"period1": int(t.timestamp()), "period2": int(stop.timestamp()),
                                         "interval": interval, "includePrePost": "false"},
                                 headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
                if r.status_code == 200:
                    res = (r.json().get("chart") or {}).get("result") or []
                    if res:
                        q = res[0]["indicators"]["quote"][0].get("close") or []
                        for a, c in zip(res[0].get("timestamp") or [], q):
                            if c is not None:
                                out[int(a) + BAR[interval]] = float(c)
                    break
            except (requests.RequestException, ValueError, KeyError, IndexError):
                pass
            time.sleep(3 * (i + 1))
        t = stop
        time.sleep(0.5)
    return sorted(out.items())


def lookup(series_px, max_age):
    times = [p[0] for p in series_px]

    def at(t):
        i = bisect_right(times, t) - 1
        return series_px[i] if i >= 0 and t - times[i] <= max_age else None
    return at


def fair(m, s, sig, tau):
    def above(x):
        return norm_cdf(math.log(s / float(x)) / (sig * math.sqrt(tau)))
    st = m.get("strike_type")
    if st == "greater" and m.get("floor") is not None:
        return above(m["floor"])
    if st == "less" and m.get("cap") is not None:
        return 1 - above(m["cap"])
    if st == "between" and m.get("floor") is not None and m.get("cap") is not None:
        return max(above(m["floor"]) - above(m["cap"]), 0.0)
    return None


def analyse(series, sym, vsym):
    data = load(series)
    if not data:
        return f"# {series}\n\nNo Kalshi history downloaded yet.\n", None
    closes = [ts(m["close_time"]) for d in data.values() for m in d["markets"]]
    lo = datetime.fromtimestamp(min(closes), timezone.utc) - timedelta(days=5)
    hi = datetime.fromtimestamp(max(closes), timezone.utc)
    px, vx = yahoo(sym, lo, hi), yahoo(vsym, lo, hi)
    if len(px) < 500 or len(vx) < 500:
        return f"# {series}\n\nYahoo prices unavailable ({len(px)} / {len(vx)} bars).\n", None
    spot, vol = lookup(px, 3600), lookup(vx, 3600)

    prepared = defaultdict(lambda: defaultdict(list))      # (h, si) -> week -> [options per event]
    market_only = defaultdict(lambda: defaultdict(list))   # (h, band) -> week -> [(pnl, cost)]
    calib = defaultdict(list)
    brier = defaultdict(lambda: [0.0, 0.0, 0])
    n_events = 0
    for ev, d in data.items():
        ms = [m for m in d["markets"] if m.get("result") in ("yes", "no")]
        if not ms:
            continue
        close = max(ts(m["close_time"]) for m in ms)
        n_events += 1
        wk = week_of(close)
        for h in HOURS:
            cut = close - h * 3600
            sp, vv = spot(cut), vol(cut)
            quotes = []
            for m in ms:
                c = book_at(d["candles"].get(m["ticker"]), cut, max_age=60)
                if c:
                    quotes.append((m, c[1], c[2], m["result"] == "yes"))
            if not quotes:
                continue
            for m, bid, ask, won in quotes:
                calib[h].append(((bid + ask) / 2, won))
            # market-only: one trade per event, the side whose price sits nearest the band's middle
            for band in BANDS:
                best = None
                for m, bid, ask, won in quotes:
                    for price, w in ((ask, won), (1 - bid, not won)):
                        if band[0] <= price < band[1]:
                            dist = abs(price - sum(band) / 2)
                            if best is None or dist < best[0]:
                                best = (dist, price, w)
                if best:
                    c_ = cost_of(best[1])
                    market_only[(h, band)][wk].append(((1.0 if best[2] else 0.0) - c_, c_))
            if not sp or not vv:
                continue
            tau = close - sp[0]
            for si, sc in enumerate(SCALES):
                sig = vv[1] / 100 / math.sqrt(TRADING_SEC_PER_YEAR) * sc
                o = []
                for m, bid, ask, won in quotes:
                    q = fair(m, sp[1], sig, tau)
                    if q is None:
                        continue
                    mid = (bid + ask) / 2
                    o += [("yes", ask, mid, q, won), ("no", 1 - bid, 1 - mid, 1 - q, not won)]
                    if sc == 0.9 and 0.03 < mid < 0.97:
                        b = brier[h]
                        b[0] += (q - won) ** 2
                        b[1] += (mid - won) ** 2
                        b[2] += 1
                if o:
                    prepared[(h, si)][wk].append(o)

    weeks = sorted({w for by in list(prepared.values()) + list(market_only.values()) for w in by})
    out = [f"# {series}: daily close ({sym})", "",
           f"{n_events} settled days, {weeks[0] if weeks else '-'} to {weeks[-1] if weeks else '-'}; "
           f"{sym} and {vsym} hourly bars from Yahoo.", "",
           "Accuracy on brackets in play (Brier, lower is better): formula vs Kalshi's own price", "",
           "| hours before close | checks | formula | Kalshi |", "|---|---|---|---|"]
    out += [f"| {h} | {b[2]} | {b[0]/b[2]:.4f} | {b[1]/b[2]:.4f} |" for h, b in sorted(brier.items()) if b[2]]
    for h in (1, 3):
        out += ["", f"Is Kalshi's price honest? ({h} hour(s) before close: price bucket, markets, avg price, how often YES won)",
                "", "| bucket | n | avg price | YES won |", "|---|---|---|---|"]
        out += [f"| {k/10:.1f}-{(k+1)/10:.1f} | {n} | {p:.3f} | {w:.3f} |" for k, n, p, w in calibration(calib.get(h, []))]

    results = {}
    for (h, si), by in prepared.items():
        for w, e, side in itertools.product(WEIGHTS, EDGES, SIDES):
            res = defaultdict(list)
            for wk_, lists in by.items():
                for o in lists:
                    tr = best_trade(o, w, e, side)
                    if tr:
                        res[wk_].append(tr)
            results[(h, si, w, e, side)] = res

    def describe(p):
        h, si, w, e, side = p
        return f"{h}h before close, VIX x{SCALES[si]}, formula weight {w}, min edge {e}, buys {side}"
    text, ok_f = report(f"{series}: formula (index level 30 min old)", results, weeks, describe, [], warmup=4, unit="weeks")
    out += ["", text.replace("# ", "## ", 1)]
    text, ok_m = report(f"{series}: market-only (buy a side in a price band)", dict(market_only), weeks,
                        lambda p: f"{p[0]}h before close, buy the side priced {p[1][0]:.2f}-{p[1][1]:.2f}", [],
                        warmup=4, unit="weeks")
    out += ["", text.replace("# ", "## ", 1)]
    return "\n".join(out), {"formula": ok_f, "market": ok_m}


def main():
    names = sys.argv[1:] or list(PAIRS)
    sections, summary = [], ["# Stock index markets: summary", "", "| market | formula | market-only |", "|---|---|---|"]
    for s in names:
        text, v = analyse(s, *PAIRS[s])
        sections.append(text)
        if v:
            summary.append(f"| {s} | {'PASS' if v['formula'] else 'FAIL'} | {'PASS' if v['market'] else 'FAIL'} |")
    doc = "\n".join(summary) + "\n\n" + "\n\n".join(sections)
    os.makedirs("state", exist_ok=True)
    open(os.environ.get("OUT_MD", "state/research_index.md"), "w").write(doc)
    print(doc[:10000])


if __name__ == "__main__":
    main()
