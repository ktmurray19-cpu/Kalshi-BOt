"""History for the 15-minute crypto up/down markets (KXBTC15M, KXETH15M, KXSOL15M).

Each market lives 15 minutes and asks: is the price at the end >= the target (the price at the start)?
For every settled market since SINCE we keep the target, the result and all 15 one-minute
quotes (bid/ask at the end of each minute). Writes data/markets/<SERIES>_15m.json.gz:
  {ticker: {"open": unix, "close": unix, "strike": float, "result": "yes"/"no",
            "value": settle price, "rows": [[ts, bid, ask], ...]}}
Re-runs only fetch markets not already saved.
"""
import gzip
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from collect import close_of  # noqa: E402
from kalshi import Kalshi, KalshiError  # noqa: E402
from research.common import ts  # noqa: E402

SINCE = os.environ.get("SINCE", "2026-10-20T00:00:00Z")
BUDGET_MIN = float(os.environ.get("BUDGET_MIN", "240"))


def settled(k, series, since):
    out, cursor = [], None
    while True:
        p = {"series_ticker": series, "status": "settled", "limit": 1000, "min_close_ts": since}
        if cursor:
            p["cursor"] = cursor
        d = k._req("GET", "/markets", params=p)
        out += d.get("markets") or []
        cursor = d.get("cursor")
        if not cursor or not d.get("markets"):
            return out


def main():
    k = Kalshi.from_env()
    t0 = time.time()
    since = ts(SINCE)
    for series in sys.argv[1:] or ["KXBTC15M", "KXETH15M", "KXSOL15M"]:
        path = f"data/markets/{series}_15m.json.gz"
        out = json.load(gzip.open(path, "rt")) if os.path.exists(path) else {}
        ms = [m for m in settled(k, series, since) if m["ticker"] not in out and m.get("result") in ("yes", "no")]
        ms.sort(key=lambda m: m["close_time"], reverse=True)       # newest first
        print(f"{series}: {len(ms)} markets to fetch ({len(out)} saved)")
        for i, m in enumerate(ms):
            if time.time() - t0 > BUDGET_MIN * 60:
                print("time budget reached")
                break
            o, c = ts(m["open_time"]), ts(m["close_time"])
            try:
                d = k._req("GET", f"/series/{series}/markets/{m['ticker']}/candlesticks",
                           params={"start_ts": o - 60, "end_ts": c, "period_interval": 1})
            except KalshiError as e:
                print(f"  {m['ticker']}: {e}")
                continue
            rows = []
            for cd in d.get("candlesticks") or []:
                bid, ask = close_of(cd.get("yes_bid")), close_of(cd.get("yes_ask"))
                if bid is not None and ask is not None:
                    rows.append([cd["end_period_ts"], bid, ask])
            try:
                value = float(m["expiration_value"]) if m.get("expiration_value") else None
            except ValueError:
                value = None
            out[m["ticker"]] = {"open": o, "close": c, "strike": m.get("floor_strike"),
                                "result": m["result"], "value": value, "rows": rows}
            if i % 250 == 249:
                json.dump(out, gzip.open(path, "wt"))
                print(f"  {i+1} markets, {(time.time()-t0)/60:.0f} min")
        json.dump(out, gzip.open(path, "wt"))
        print(f"{series}: saved {len(out)} markets")


if __name__ == "__main__":
    main()
