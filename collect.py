"""Download settled Kalshi daily-high markets with hourly price history, for backtesting.

Writes one file per city series: data/hist/<SERIES>.json.gz
  {event_ticker: {"markets": [...], "candles": {ticker: [[ts, bid, ask, last, volume], ...]}}}
Prices are YES dollars. Resumable: events already saved are skipped.
"""
import datetime as dt
import gzip
import json
import os
import sys
import time

from kalshi import Kalshi, KalshiError, f_or

OUT = os.environ.get("OUT_DIR", "data/hist")
SINCE = dt.datetime.fromisoformat(os.environ.get("SINCE", "2025-12-01")).replace(tzinfo=dt.timezone.utc)
BUDGET_MIN = float(os.environ.get("BUDGET_MIN", "240"))
T0 = time.time()


def ts(s: str) -> int:
    return int(dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp())


def list_markets(k: Kalshi, series: str) -> list[dict]:
    out = []
    for path, params in (("/markets", {"status": "settled"}), ("/historical/markets", {})):
        cursor = None
        while True:
            p = {"series_ticker": series, "limit": 1000, **params}
            if cursor:
                p["cursor"] = cursor
            try:
                d = k._req("GET", path, params=p)
            except KalshiError as e:
                print(f"  {path}: {e}")
                break
            ms = d.get("markets") or []
            out += ms
            cursor = d.get("cursor")
            if not cursor or not ms or min(ts(m["close_time"]) for m in ms) < SINCE.timestamp():
                break
    seen, uniq = set(), []
    for m in out:
        if m["ticker"] not in seen and ts(m["close_time"]) >= SINCE.timestamp() and m.get("result") in ("yes", "no"):
            seen.add(m["ticker"])
            uniq.append(m)
    return uniq


def slim(m: dict) -> dict:
    return {
        "ticker": m["ticker"], "strike_type": m.get("strike_type"),
        "floor": m.get("floor_strike"), "cap": m.get("cap_strike"),
        "result": m.get("result"), "value": f_or(m.get("expiration_value"), None),
        "open_time": m.get("open_time"), "close_time": m.get("close_time"),
        "volume": f_or(m.get("volume_fp"), 0.0),
        "title": m.get("title"), "sub": m.get("yes_sub_title"),
    }


def close_of(x):
    """Live candles say close_dollars; archived ones say close."""
    x = x or {}
    return f_or(x.get("close_dollars", x.get("close")), None)


def parse(cs):
    rows = []
    for c in cs or []:
        vol = f_or(c.get("volume_fp", c.get("volume")), 0.0)
        rows.append([c["end_period_ts"], close_of(c.get("yes_bid")), close_of(c.get("yes_ask")),
                     close_of(c.get("price")), vol])
    return rows


def has_prices(candles: dict) -> bool:
    return any(r[1] is not None for rows in candles.values() for r in rows)


NEAR_PCT = float(os.environ.get("NEAR_PCT", "0"))   # >0: for archived markets, only strikes this close to the settle value


def near(m: dict) -> bool:
    v = f_or(m.get("expiration_value"), None)
    ks = [f_or(m.get(x), None) for x in ("floor_strike", "cap_strike")]
    ks = [x for x in ks if x]
    if not NEAR_PCT or not v or not ks:
        return True
    return any(abs(x / v - 1) <= NEAR_PCT for x in ks)


def candles(k: Kalshi, series: str, event: str, ms: list[dict]) -> dict:
    start = min(ts(m["open_time"]) for m in ms) - 3600
    end = max(ts(m["close_time"]) for m in ms) + 3600
    q = {"start_ts": start, "end_ts": end, "period_interval": 60}
    d = k._req("GET", f"/series/{series}/events/{event}/candlesticks", params=q)
    out = {tk: parse(cs) for tk, cs in zip(d.get("market_tickers") or [], d.get("market_candlesticks") or [])}
    if has_prices(out):
        return out
    # Markets settled before Kalshi's archive cutoff are served one at a time from /historical.
    for m in ms:
        if not near(m):
            out[m["ticker"]] = []
            continue
        try:
            h = k._req("GET", f"/historical/markets/{m['ticker']}/candlesticks", params=q)
            out[m["ticker"]] = parse(h.get("candlesticks"))
        except KalshiError:
            out[m["ticker"]] = []
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    k = Kalshi.from_env()
    only = sys.argv[1:]
    if only:
        series = only                      # any Kalshi series, named explicitly
    else:
        series = [s["ticker"] for s in k.weather_series() if s["ticker"].startswith("KXHIGH")]
    print(f"{len(series)} series since {SINCE.date()}, signed={k.authed}")
    for s in series:
        path = f"{OUT}/{s}.json.gz"
        data = json.load(gzip.open(path, "rt")) if os.path.exists(path) else {}
        ms = list_markets(k, s)
        by_event: dict[str, list] = {}
        for m in ms:
            by_event.setdefault(m["event_ticker"], []).append(m)
        newest = {e: max(ts(m["close_time"]) for m in v) for e, v in by_event.items()}
        done = {e for e, v in data.items() if has_prices(v["candles"])}
        todo = sorted((e for e in by_event if e not in done), key=lambda e: -newest[e])
        print(f"{s}: {len(ms)} markets, {len(by_event)} events, {len(todo)} to fetch")
        empty_run = 0
        for i, e in enumerate(todo):
            if time.time() - T0 > BUDGET_MIN * 60:
                break
            try:
                cs = candles(k, s, e, by_event[e])
            except KalshiError as err:
                print(f"  {e}: {err}")
                continue
            n = sum(r[1] is not None for v in cs.values() for r in v)
            data[e] = {"markets": [slim(m) for m in by_event[e]], "candles": cs}
            empty_run = empty_run + 1 if n == 0 else 0
            if empty_run >= 15:
                print(f"  no price history before {e}; stopping this series")
                break
            if i % 50 == 49:
                json.dump(data, gzip.open(path, "wt"))
        json.dump(data, gzip.open(path, "wt"))
        print(f"  saved {len(data)} events, {(time.time()-T0)/60:.0f} min elapsed")
        if time.time() - T0 > BUDGET_MIN * 60:
            print("time budget reached; rerun to continue")
            break


if __name__ == "__main__":
    main()
