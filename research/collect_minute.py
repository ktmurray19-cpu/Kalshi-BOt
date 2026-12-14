"""Minute-by-minute books for the hourly crypto markets (each one lives for 60 minutes).

Uses the event list already in data/markets/<SERIES>.json.gz, asks Kalshi for 1-minute candles
per event, and keeps only strikes that were ever in play (mid between 3 and 97 cents), so the
file stays small. Writes data/markets/<SERIES>_1m.json.gz:
  {event: {"close": unix, "value": settle price,
           "strikes": {floor: {"result": "yes"/"no", "rows": [[ts, bid, ask], ...]}}}}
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

BUDGET_MIN = float(os.environ.get("BUDGET_MIN", "200"))
WINDOW = 20 * 60        # Kalshi caps candles per request, so ask for the hour in 20-minute pieces
SUFFIX = os.environ.get("SUFFIX", "_1m_full")


def main():
    k = Kalshi.from_env()
    t0 = time.time()
    for series in sys.argv[1:] or ["KXBTCD", "KXETHD"]:
        src = json.load(gzip.open(f"data/markets/{series}.json.gz", "rt"))
        out_path = f"data/markets/{series}{SUFFIX}.json.gz"
        out = json.load(gzip.open(out_path, "rt")) if os.path.exists(out_path) else {}
        todo = sorted((e for e in src if e not in out), reverse=True)
        print(f"{series}: {len(todo)} events to fetch")
        for i, ev in enumerate(todo):
            if time.time() - t0 > BUDGET_MIN * 60:
                print("time budget reached")
                break
            ms = src[ev]["markets"]
            start = min(ts(m["open_time"]) for m in ms)
            close = max(ts(m["close_time"]) for m in ms)
            if close - start > 2 * 3600:          # the daily 25h event: keep only its last 2 hours
                start = close - 2 * 3600
            res = {m["ticker"]: m for m in ms}
            per = {}
            failed = False
            for w0 in range(start, close, WINDOW):
                try:
                    d = k._req("GET", f"/series/{series}/events/{ev}/candlesticks",
                               params={"start_ts": w0, "end_ts": min(w0 + WINDOW, close), "period_interval": 1})
                except KalshiError as e:
                    print(f"  {ev}: {e}")
                    failed = True
                    break
                for tk, cs in zip(d.get("market_tickers") or [], d.get("market_candlesticks") or []):
                    for c in cs or []:
                        bid, ask = close_of(c.get("yes_bid")), close_of(c.get("yes_ask"))
                        if bid is not None and ask is not None:
                            per.setdefault(tk, {})[c["end_period_ts"]] = [c["end_period_ts"], bid, ask]
            if failed:
                continue
            strikes = {}
            for tk, byts in per.items():
                rows = [byts[t] for t in sorted(byts)]
                m = res.get(tk)
                if m and m.get("floor") is not None and any(0.03 < (r[1] + r[2]) / 2 < 0.97 for r in rows):
                    strikes[str(m["floor"])] = {"result": m["result"], "rows": rows}
            vals = [m["value"] for m in ms if m.get("value") is not None]
            out[ev] = {"close": close, "value": vals[0] if vals else None, "strikes": strikes}
            if i % 100 == 99:
                json.dump(out, gzip.open(out_path, "wt"))
                print(f"  {i+1} events, {(time.time()-t0)/60:.0f} min")
        json.dump(out, gzip.open(out_path, "wt"))
        print(f"{series}: saved {len(out)} events")


if __name__ == "__main__":
    main()
