"""Download 1-minute crypto prices once and save them in the repo, so every later test runs
locally in seconds instead of re-downloading in GitHub Actions.

Saves data/prices/<source>_<pair>_1m.json.gz as [[minute_end_unix, close], ...] and
state/price_sources.md listing which exchanges and indicators are reachable.
"""
import gzip
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from research.crypto_hourly import coinbase_1m  # noqa: E402

SINCE = datetime.fromisoformat(os.environ.get("SINCE", "2026-10-15")).replace(tzinfo=timezone.utc)
OUT = "data/prices"
UA = {"User-Agent": "research"}


def save(name, rows):
    os.makedirs(OUT, exist_ok=True)
    json.dump(rows, gzip.open(f"{OUT}/{name}_1m.json.gz", "wt"))
    print(f"{name}: {len(rows)} minutes")


def bitstamp(pair, start, end):
    out = {}
    t = int(start.timestamp())
    stop = int(end.timestamp())
    while t < stop:
        for i in range(5):
            try:
                r = requests.get(f"https://www.bitstamp.net/api/v2/ohlc/{pair}/",
                                 params={"step": 60, "limit": 1000, "start": t}, headers=UA, timeout=30)
                if r.status_code == 200:
                    for c in r.json()["data"]["ohlc"]:
                        out[int(c["timestamp"]) + 60] = float(c["close"])
                    break
            except (requests.RequestException, KeyError, ValueError):
                pass
            time.sleep(2 * (i + 1))
        t += 1000 * 60
        time.sleep(0.3)
    return sorted(out.items())


def deribit_dvol(cur, start, end):
    out = {}
    t = int(start.timestamp() * 1000)
    stop = int(end.timestamp() * 1000)
    while t < stop:
        try:
            r = requests.get("https://www.deribit.com/api/v2/public/get_volatility_index_data",
                             params={"currency": cur, "start_timestamp": t, "end_timestamp": min(t + 999 * 60_000, stop),
                                     "resolution": "60"}, headers=UA, timeout=30)
            d = r.json().get("result", {}).get("data") or []
        except (requests.RequestException, ValueError):
            d = []
        for row in d:                      # [ts_ms, open, high, low, close]
            out[row[0] // 1000 + 60] = float(row[4])
        t += 1000 * 60_000
        time.sleep(0.3)
    return sorted(out.items())


def probe():
    """Which other price sources answer from here (some exchanges block US servers)."""
    urls = {
        "binance.com": "https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=1m&limit=1",
        "binance.us": "https://api.binance.us/api/v3/klines?symbol=BTCUSDT&interval=1m&limit=1",
        "okx": "https://www.okx.com/api/v5/market/candles?instId=BTC-USDT&bar=1m&limit=1",
        "bybit": "https://api.bybit.com/v5/market/kline?category=linear&symbol=BTCUSDT&interval=1&limit=1",
        "kraken": "https://api.kraken.com/0/public/OHLC?pair=XBTUSD&interval=1",
        "gemini": "https://api.gemini.com/v2/candles/btcusd/1m",
        "deribit": "https://www.deribit.com/api/v2/public/get_index_price?index_name=btc_usd",
        "cf-benchmarks": "https://www.cfbenchmarks.com/data/indices/BRTI",
    }
    rows = []
    for name, u in urls.items():
        try:
            r = requests.get(u, headers=UA, timeout=15)
            rows.append(f"| {name} | {r.status_code} | {r.text[:80].replace('|', '/')!r} |")
        except requests.RequestException as e:
            rows.append(f"| {name} | error | {str(e)[:60]!r} |")
    return rows


def main():
    end = datetime.now(timezone.utc)
    start = SINCE - timedelta(days=1)
    for pair in ("BTC-USD", "ETH-USD", "SOL-USD"):
        save(f"coinbase_{pair}", coinbase_1m(pair, start, end))
    for pair in ("btcusd", "ethusd"):
        save(f"bitstamp_{pair}", bitstamp(pair, start, end))
    for cur in ("BTC", "ETH"):
        save(f"deribit_dvol_{cur}", deribit_dvol(cur, start, end))
    doc = ["# Price sources reachable from GitHub Actions", "", "| source | status | sample |", "|---|---|---|"] + probe()
    open("state/price_sources.md", "w").write("\n".join(doc) + "\n")
    print("\n".join(doc))


if __name__ == "__main__":
    main()
