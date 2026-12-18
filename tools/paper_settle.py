"""Settle the crypto scanner's paper log (state/crypto_paper.csv) from Kalshi's public market data,
then write state/crypto_paper.md: would the formula have beaten Kalshi on every 15-min market it saw?
No money, no API key. Run from the 30-min bot."""
import csv
import math
import os
import sys
from datetime import datetime, timezone

import requests

PAPER, MD = "state/crypto_paper.csv", "state/crypto_paper.md"
API = "https://api.elections.kalshi.com/trade-api/v2/markets/"


def settle(rows):
    now = datetime.now(timezone.utc)
    for r in rows:
        if r["result"] or not r["side"] or datetime.fromisoformat(r["close_utc"]) > now:
            continue
        try:
            res = requests.get(API + r["ticker"], timeout=10).json()["market"].get("result")
        except (requests.RequestException, KeyError, ValueError):
            continue
        if res in ("yes", "no"):
            r["result"] = res
            r["pnl"] = round((1.0 if res == r["side"] else 0.0) - float(r["price"]) - float(r["fee"]), 4)


def stats(rows):
    if not rows:
        return "0 bets"
    p = [float(r["pnl"]) for r in rows]
    cost = sum(float(r["price"]) + float(r["fee"]) for r in rows)
    n, mean = len(p), sum(p) / len(p)
    sd = math.sqrt(sum((x - mean) ** 2 for x in p) / (n - 1)) if n > 1 else 0
    t = mean / (sd / math.sqrt(n)) if sd else 0
    return f"{n} bets, P&L ${sum(p):+.2f} on ${cost:.2f} staked ({sum(p) / cost * 100:+.1f}%), t = {t:+.2f}"


def report(rows):
    done = [r for r in rows if r["result"]]
    L = ["# Crypto formula, paper test (no money)", "",
         f"Updated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC. One pretend 1-contract bet on the formula's "
         "better side for every 15-min market the scanner looks at (10 min before close), at the real ask.", "",
         f"- logged {len(rows)}, settled {len(done)}",
         f"- every market: {stats(done)}"]
    for lo in (0.0, 0.03, 0.05):
        L.append(f"- edge >= {lo * 100:.0f}c: {stats([r for r in done if float(r['edge']) >= lo])}")
    for coin in ("BTC", "ETH", "SOL"):
        L.append(f"- {coin}, edge >= 3c: {stats([r for r in done if coin in r['ticker'] and float(r['edge']) >= 0.03])}")
    L += ["", "Pass mark (HANDOFF scale-up rule): about 300 settled bets at edge >= 3c, +3% or better, t >= 2."]
    open(MD, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    if not os.path.exists(PAPER):
        sys.exit(0)
    rows = list(csv.DictReader(open(PAPER)))
    fields = list(rows[0].keys()) if rows else []
    settle(rows)
    with open(PAPER, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    report(rows)


if __name__ == "__main__":
    main()
