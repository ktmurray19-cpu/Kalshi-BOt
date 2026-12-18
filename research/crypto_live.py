"""Live, small-money test: bet the 15-minute crypto markets with the fair-value formula.

User asked for this knowing the backtest lost money on average; it is capped at BUDGET dollars.
Rule (the best whole-period settings from research/crypto_15m.py, BTC: +7.8% in-sample,
not confirmed out-of-sample):
  - when about 10 minutes are left in a 15-minute market
  - fair = N( ln(spot / target) / (vol * sqrt(time left)) ), vol from the last 120 one-minute returns
  - blend: 50% formula + 50% Kalshi's own mid price
  - buy 1 contract of whichever side (YES or NO) has the bigger edge, if edge >= MIN_EDGE after the fee
  - immediate-or-cancel at the asking price: we either get it now or not at all
Stops when BUDGET is spent. Logs to state/crypto_live.csv and state/crypto_live.md.
"""
import csv
import json
import math
import os
import sys
import time
import uuid
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")      # daily limits reset at midnight Eastern

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config  # noqa: E402
from kalshi import Kalshi, KalshiError, f_or  # noqa: E402
from research.common import norm_cdf, ts  # noqa: E402

PAIRS = {"KXBTC15M": "BTC-USD", "KXETH15M": "ETH-USD", "KXSOL15M": "SOL-USD"}
BUDGET = float(os.environ.get("BUDGET", "7"))
RUN_MIN = float(os.environ.get("RUN_MIN", "180"))
MIN_EDGE = float(os.environ.get("MIN_EDGE", "0.02"))
MAX_LOSS = float(os.environ.get("MAX_LOSS", "3"))      # stop betting once settled losses reach this
DAILY_BUDGET = float(os.environ.get("DAILY_BUDGET", "10"))     # across all runs in one UTC day
DAILY_MAX_LOSS = float(os.environ.get("DAILY_MAX_LOSS", "5"))
WEIGHT, VOL_MIN, LEFT = 0.5, 120, (9.5 * 60, 10.5 * 60)
LOG, MD = "state/crypto_live.csv", "state/crypto_live.md"
NOW = os.environ.get("MODE", "") == "now"      # bet the current markets immediately, split BUDGET evenly
FIELDS = ["ticker", "close_utc", "side", "count", "price", "fee", "fair", "kalshi_mid", "edge", "result", "pnl"]


def fee(p):
    return math.ceil(config.FEE_RATE * p * (1 - p) * 100 - 1e-9) / 100


def coinbase(product):
    """(spot, per-second vol) from Coinbase: last trade and the last VOL_MIN one-minute closes."""
    spot = float(requests.get(f"https://api.exchange.coinbase.com/products/{product}/ticker", timeout=10).json()["price"])
    c = requests.get(f"https://api.exchange.coinbase.com/products/{product}/candles",
                     params={"granularity": 60}, timeout=10).json()          # newest first, up to 300
    closes = [float(x[4]) for x in sorted(c[:VOL_MIN + 1])]
    r = [math.log(closes[i] / closes[i - 1]) for i in range(1, len(closes))]
    vol = math.sqrt(sum(x * x for x in r) / len(r) / 60.0)
    return spot, vol


def decide(spot, vol, target, secs_left, yes_bid, yes_ask, min_edge=MIN_EDGE):
    """Returns (side, price, fair_yes, mid, edge) or None."""
    if not (0 < yes_bid < yes_ask < 1) or vol <= 0:
        return None
    tau = max(secs_left - 40, 20)                    # the final value is a 60-second average
    fair = norm_cdf(math.log(spot / target) / (vol * math.sqrt(tau)))
    mid = (yes_bid + yes_ask) / 2
    best = None
    for side, price, q in (("yes", yes_ask, WEIGHT * fair + (1 - WEIGHT) * mid),
                           ("no", 1 - yes_bid, WEIGHT * (1 - fair) + (1 - WEIGHT) * (1 - mid))):
        if not (config.PRICE_MIN <= price <= config.PRICE_MAX):
            continue
        edge = q - price - fee(price)
        if min_edge <= edge <= config.MAX_EDGE and (best is None or edge > best[4]):
            best = (side, round(price, 2), fair, mid, edge)
    return best


PAPER = "state/crypto_paper.csv"
PAPER_FIELDS = ["ticker", "close_utc", "secs_left", "spot", "target", "vol", "fair", "yes_bid", "yes_ask",
                "side", "price", "fee", "edge", "result", "pnl"]


def paper_row(tk, close, spot, vol, target, left, yb, ya):
    """Record the formula's best side on every market we look at, bet or not (free evidence, no money).
    tools/paper_settle.py fills in result and pnl later. Never lets an error reach the live loop."""
    try:
        p = decide(spot, vol, target, left, yb, ya, min_edge=-1.0)
        tau = max(left - 40, 20)
        fair = norm_cdf(math.log(spot / target) / (vol * math.sqrt(tau))) if vol > 0 else ""
        new = not os.path.exists(PAPER)
        with open(PAPER, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=PAPER_FIELDS)
            if new:
                w.writeheader()
            w.writerow({"ticker": tk, "close_utc": datetime.fromtimestamp(close, timezone.utc).isoformat(timespec="seconds"),
                        "secs_left": int(left), "spot": spot, "target": target, "vol": f"{vol:.3e}",
                        "fair": round(fair, 4) if fair != "" else "", "yes_bid": yb, "yes_ask": ya,
                        "side": p[0] if p else "", "price": p[1] if p else "", "fee": fee(p[1]) if p else "",
                        "edge": round(p[4], 4) if p else "", "result": "", "pnl": ""})
    except Exception as e:      # noqa: BLE001
        print(f"  paper log error: {e}")


def transfer(k, dollars, to_shard, from_shard=0):
    """Move cash between Kalshi's exchange shards (crypto markets trade on their own shard,
    and API orders are not funded automatically)."""
    body = {"source": "event_contract", "destination": "event_contract", "amount": int(round(dollars * 10000)),
            "source_exchange_shard": from_shard, "destination_exchange_shard": to_shard,
            "client_transfer_id": str(uuid.uuid4())}
    r = k._req("POST", "/portfolio/intra_exchange_instance_transfer", body=body, auth=True)
    print(f"  moved ${dollars:.2f} from shard {from_shard} to shard {to_shard}: {json.dumps(r)[:200]}")
    return r


def shard_balance(k, shard):
    """Our available cash on one exchange shard, in dollars."""
    d = k._req("GET", "/portfolio/balance", params={"exchange_index": shard, "subaccount": 0}, auth=True)
    return f_or(d.get("balance"), 0) / 100


def sweep(k, shard):
    """Move all available cash on a crypto shard back to the main balance."""
    try:
        cash = shard_balance(k, shard)
        if cash >= 0.01:
            transfer(k, cash, 0, from_shard=shard)
    except KalshiError as e:
        print(f"  could not sweep shard {shard}: {e}")


def sweep_all(k):
    """Bring back cash left on any non-main shard (for example by a run that was stopped early)."""
    try:
        d = k._req("GET", "/portfolio/balance", auth=True)
        for b in d.get("balance_breakdown") or []:
            shard = int(b.get("exchange_index") or 0)
            if shard:
                sweep(k, shard)
    except KalshiError as e:
        print(f"  could not read shard balances: {e}")


def write_row(row):
    os.makedirs("state", exist_ok=True)
    new = not os.path.exists(LOG)
    with open(LOG, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)


def summary():
    rows = list(csv.DictReader(open(LOG))) if os.path.exists(LOG) else []
    done = [r for r in rows if r["result"] in ("yes", "no")]
    spent = sum(float(r.get("count") or 1) * (float(r["price"]) + float(r["fee"])) for r in rows)
    pnl = sum(float(r["pnl"]) for r in done)
    wins = sum(1 for r in done if float(r["pnl"]) > 0)
    L = ["# Live crypto bets with the formula (15-minute markets)", "",
         f"Updated {datetime.now(timezone.utc).isoformat(timespec='seconds')}", "",
         f"- bets: {len(rows)}, settled {len(done)}, won {wins}",
         f"- spent ${spent:.2f} (budget ${BUDGET:.2f})",
         f"- profit/loss so far: ${pnl:+.2f}", "",
         "| market | bought | contracts | price | formula said YES | Kalshi mid | result | P&L |", "|---|---|---|---|---|---|---|---|"]
    L += [f"| {r['ticker']} | {r['side'].upper()} | {r.get('count') or 1} | {float(r['price']):.2f} | {float(r['fair']):.2f} | "
          f"{float(r['kalshi_mid']):.2f} | {r['result'] or 'pending'} | {r['pnl'] or ''} |" for r in rows]
    open(MD, "w").write("\n".join(L) + "\n")
    print("\n".join(L[:8]))


def today_so_far(day=None):
    """(spent, settled P&L) for bets placed today (Eastern time), from the log (all earlier runs)."""
    day = day or datetime.now(ET).date().isoformat()
    rows = list(csv.DictReader(open(LOG))) if os.path.exists(LOG) else []
    def placed_day(r):                 # bets are placed up to 15 minutes before the close
        return (datetime.fromisoformat(r["close_utc"]) - timedelta(minutes=15)).astimezone(ET).date().isoformat()
    rows = [r for r in rows if placed_day(r) == day]
    spent = sum(float(r.get("count") or 1) * (float(r["price"]) + float(r["fee"])) for r in rows)
    return spent, sum(float(r["pnl"] or 0) for r in rows)


def main():
    global BUDGET
    k = Kalshi.from_env()
    if not k.authed:
        sys.exit("no API key")
    if not NOW:              # a "bet now" run can overlap a scanning run, so it never sweeps
        sweep_all(k)
    day_spent, day_pnl = today_so_far()
    room = min(DAILY_BUDGET - day_spent, DAILY_MAX_LOSS + day_pnl)
    print(f"today so far: spent ${day_spent:.2f}, P&L ${day_pnl:+.2f}; this run may spend up to ${max(0, min(BUDGET, room)):.2f}")
    BUDGET = max(0.0, min(BUDGET, room))
    end, spent, seen, open_bets = time.time() + RUN_MIN * 60, 0.0, set(), {}
    funded = {}            # shard -> dollars we moved there
    done_bets = []
    while True:
        now = time.time()
        if now > end and not open_bets:
            break
        if now > end + 20 * 60:
            print("giving up waiting for settlement")
            break
        try:
            pnl = sum(b["pnl"] for b in done_bets)
            if now <= end and spent < BUDGET and pnl > -MAX_LOSS and not (NOW and len(seen) >= len(PAIRS)):
                for series, product in PAIRS.items():
                    d = k._req("GET", "/markets", params={"series_ticker": series, "status": "open", "limit": 20})
                    ms = [m for m in d.get("markets") or [] if ts(m["close_time"]) > now]
                    if not ms:
                        continue
                    m = min(ms, key=lambda m: ts(m["close_time"]))
                    tk, close = m["ticker"], ts(m["close_time"])
                    left = close - time.time()
                    window = (4 * 60, 15 * 60) if NOW else LEFT
                    if tk in seen or not (window[0] <= left <= window[1]):
                        continue
                    seen.add(tk)
                    m = k.market(tk)
                    shard = int(m.get("exchange_index") or 0)
                    target = f_or(m.get("floor_strike"), 0)
                    spot, vol = coinbase(product)
                    yb, ya = f_or(m.get("yes_bid_dollars"), 0), f_or(m.get("yes_ask_dollars"), 0)
                    pick = decide(spot, vol, target, left, yb, ya, min_edge=-1.0 if NOW else MIN_EDGE) if target else None
                    if target and not NOW:
                        paper_row(tk, close, spot, vol, target, left, yb, ya)
                    if not pick:
                        print(f"{tk}: no bet (target {target}, spot {spot:.2f}, bid/ask {yb}/{ya})")
                        continue
                    side, price, fair, mid, edge = pick
                    n = max(1, math.floor(BUDGET / len(PAIRS) / (price + fee(price)))) if NOW else 1
                    if spent + n * (price + fee(price)) > BUDGET + 0.01:
                        continue
                    # allow paying a little above the ask (prices move within a second), but never
                    # so much that the edge drops below the minimum; we pay the best price available
                    room = 0.02 if NOW else math.floor(max(0.0, edge - MIN_EDGE) * 100) / 100
                    limit = round(min(price + min(room, 0.02), config.PRICE_MAX), 2)
                    if shard:                # fund just this bet on the crypto shard
                        transfer(k, round(n * (limit + fee(limit)) + 0.02, 2), shard)
                        funded[shard] = True
                    r = k.buy(tk, side, n, limit)
                    n = int(f_or(r.get("fill_count") or r.get("fill_count_fp"), 0))
                    if n < 1:
                        print(f"{tk}: {side} @ up to {limit} not filled")
                        continue
                    price = round(f_or(r.get("average_fill_price"), price), 4)
                    spent += n * (price + fee(price))
                    open_bets[tk] = {"ticker": tk, "close_utc": datetime.fromtimestamp(close, timezone.utc).isoformat(timespec="seconds"),
                                     "side": side, "count": n, "price": price, "fee": fee(price), "fair": round(fair, 3),
                                     "kalshi_mid": round(mid, 3), "edge": round(edge, 3), "close": close, "shard": shard}
                    print(f"{tk}: BOUGHT {n} {side.upper()} @ {price} (formula YES {fair:.2f}, Kalshi {mid:.2f}), spent ${spent:.2f}")
            for tk, b in list(open_bets.items()):
                if time.time() < b["close"] + 30:
                    continue
                res = k.market(tk).get("result")
                if res not in ("yes", "no"):
                    continue
                b["result"] = res
                b["pnl"] = round(b["count"] * ((1.0 if res == b["side"] else 0.0) - b["price"] - b["fee"]), 2)
                write_row({f: b.get(f, "") for f in FIELDS})
                done_bets.append(b)
                print(f"{tk}: settled {res}, P&L ${b['pnl']:+.2f}")
                open_bets.pop(tk)
        except (KalshiError, requests.RequestException, KeyError, ValueError) as e:
            print(f"  error: {e}")
        time.sleep(10)
    # move what is left on the crypto shard back to the main balance
    for shard in funded:
        if not NOW:
            sweep(k, shard)
    summary()


if __name__ == "__main__":
    main()
