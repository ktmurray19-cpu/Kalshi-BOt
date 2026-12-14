"""Live 'set our own price and wait' test on Kalshi's 15-minute Bitcoin markets, tiny money.

For each 15-minute market, when about 12 minutes are left:
  - rest a buy of 1 YES contract at the best YES bid, and 1 NO contract at the best NO bid
  - post-only: Kalshi rejects the order instead of letting it pay the asking price
  - both orders expire 3 minutes before the end
If both fill, we paid under $1 for a sure $1 (the spread, minus any fees).
If only one fills, we hold a 1-contract bet: this is where waiting orders can lose
(they tend to fill just before the price moves against them).
Stops placing orders if losses reach MAX_LOSS. Logs to state/maker_trades.csv and state/maker.md.
"""
import csv
import json
import os
import sys
import time
import uuid
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kalshi import Kalshi, KalshiError, f_or  # noqa: E402
from research.common import ts  # noqa: E402

SERIES = os.environ.get("MAKER_SERIES", "KXBTC15M").split()
RUN_MIN = float(os.environ.get("RUN_MIN", "180"))
MAX_LOSS = float(os.environ.get("MAX_LOSS", "3.0"))
QUOTE_LEFT = (11 * 60, 13 * 60)      # place orders while 11-13 minutes are left
EXPIRE_LEFT = 180
LOG = f"state/maker_trades_{'_'.join(SERIES)}.csv"
FIELDS = ["ticker", "close_utc", "yes_bid", "yes_ask", "yes_filled", "no_filled", "fees", "cost", "result", "pnl", "note"]


def now():
    return time.time()


def iso(t):
    return datetime.fromtimestamp(t, timezone.utc).isoformat(timespec="seconds")


class Maker:
    def __init__(self, k, clock=now, sleep=time.sleep):
        self.k, self.clock, self.sleep = k, clock, sleep
        self.quoted = {}          # ticker -> {"close", "yb", "ya", "orders": {side: order_id}}
        self.done = set()
        self.pnl = 0.0
        self.rows = []

    def current_markets(self):
        out = []
        for s in SERIES:
            d = self.k._req("GET", "/markets", params={"series_ticker": s, "status": "open", "limit": 20})
            t = self.clock()
            ms = [m for m in d.get("markets") or [] if ts(m["close_time"]) > t]
            if ms:
                out.append(min(ms, key=lambda m: ts(m["close_time"])))
        return out

    def place(self, ticker, book_side, yes_px, close):
        body = {"ticker": ticker, "client_order_id": f"maker-{uuid.uuid4().hex[:20]}", "side": book_side,
                "count": "1", "price": f"{yes_px:.4f}", "time_in_force": "good_till_canceled",
                "expiration_time": int(close - EXPIRE_LEFT), "post_only": True,
                "self_trade_prevention_type": "taker_at_cross"}
        try:
            r = self.k._req("POST", "/portfolio/events/orders", body=body, auth=True)
            return r.get("order_id")
        except KalshiError as e:
            print(f"  order rejected ({book_side} {yes_px}): {e}")
            return None

    def maybe_quote(self, m):
        tk, close = m["ticker"], ts(m["close_time"])
        left = close - self.clock()
        if tk in self.quoted or not (QUOTE_LEFT[0] <= left <= QUOTE_LEFT[1]):
            return
        if self.pnl <= -MAX_LOSS:
            return
        m = self.k._req("GET", f"/markets/{tk}")["market"]        # fresh quote right before placing
        yb, ya = f_or(m.get("yes_bid_dollars"), 0), f_or(m.get("yes_ask_dollars"), 0)
        rec = {"close": close, "yb": yb, "ya": ya, "orders": {}}
        self.quoted[tk] = rec
        if not (0.15 <= (yb + ya) / 2 <= 0.85 and 0 < ya - yb <= 0.03):
            rec["note"] = "skipped: lopsided or wide market"
            print(f"{tk}: skip (bid {yb} ask {ya})")
            return
        rec["orders"]["yes"] = self.place(tk, "bid", yb, close)         # buy YES at the YES bid
        rec["orders"]["no"] = self.place(tk, "ask", ya, close)          # buy NO at the NO bid (= sell YES at the ask)
        print(f"{tk}: resting YES @ {yb:.2f} and NO @ {1 - ya:.2f}, {left/60:.1f} min left")

    def order_fill(self, oid):
        if not oid:
            return 0.0, 0.0, 0.0
        o = self.k._req("GET", f"/portfolio/orders/{oid}", auth=True).get("order") or {}
        if o.get("status") == "resting":                       # should have expired; make sure
            try:
                self.k._req("DELETE", f"/portfolio/events/orders/{oid}", auth=True)
            except KalshiError:
                pass
        filled = f_or(o.get("fill_count_fp"), 0)
        fees = f_or(o.get("maker_fees_dollars"), 0) + f_or(o.get("taker_fees_dollars"), 0)
        yes_px = f_or(o.get("yes_price_dollars"), 0)
        return filled, fees, yes_px

    def maybe_settle(self, tk):
        rec = self.quoted[tk]
        if tk in self.done or self.clock() < rec["close"] + 30:
            return
        m = self.k._req("GET", f"/markets/{tk}")["market"]
        result = m.get("result")
        if result not in ("yes", "no"):
            return
        yf, yfee, ypx = self.order_fill(rec["orders"].get("yes"))
        nf, nfee, npx = self.order_fill(rec["orders"].get("no"))
        cost = yf * ypx + nf * (1 - npx) + yfee + nfee
        payout = (yf if result == "yes" else 0) + (nf if result == "no" else 0)
        pnl = round(payout - cost, 4)
        self.pnl += pnl
        self.done.add(tk)
        row = {"ticker": tk, "close_utc": iso(rec["close"]), "yes_bid": rec["yb"], "yes_ask": rec["ya"],
               "yes_filled": yf, "no_filled": nf, "fees": round(yfee + nfee, 4), "cost": round(cost, 4),
               "result": result, "pnl": pnl, "note": rec.get("note", "")}
        self.rows.append(row)
        write_row(row)
        print(f"{tk}: settled {result}, filled YES {yf} NO {nf}, fees ${yfee + nfee:.2f}, P&L ${pnl:+.2f} (total ${self.pnl:+.2f})")

    def run(self, minutes):
        end = self.clock() + minutes * 60
        while True:
            t = self.clock()
            open_left = [tk for tk in self.quoted if tk not in self.done]
            if t > end and not open_left:
                break
            if t > end + 30 * 60:
                print("giving up waiting for settlement")
                break
            try:
                if t <= end:
                    for m in self.current_markets():
                        self.maybe_quote(m)
                for tk in open_left:
                    self.maybe_settle(tk)
            except KalshiError as e:
                print(f"  api error: {e}")
            self.sleep(10)


def write_row(row):
    new = not os.path.exists(LOG)
    with open(LOG, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow(row)


def summary():
    import glob
    rows = [r for f in sorted(glob.glob("state/maker_trades*.csv")) for r in csv.DictReader(open(f))]
    traded = [r for r in rows if float(r["yes_filled"]) + float(r["no_filled"]) > 0]
    both = [r for r in traded if float(r["yes_filled"]) > 0 and float(r["no_filled"]) > 0]
    pnl = sum(float(r["pnl"]) for r in rows)
    fees = sum(float(r["fees"]) for r in rows)
    L = ["# Live 'set our own price and wait' test: 15-minute crypto", "",
         f"Updated {iso(now())}", "",
         f"- markets quoted: {len(rows)}",
         f"- markets with at least one fill: {len(traded)}",
         f"- both sides filled (locked-in spread): {len(both)}",
         f"- only one side filled (a real bet): {len(traded) - len(both)}",
         f"- fees paid: ${fees:.2f}",
         f"- total profit/loss: ${pnl:+.2f}", "",
         "| market | YES bid/ask | filled YES/NO | result | P&L |", "|---|---|---|---|---|"]
    L += [f"| {r['ticker']} | {float(r['yes_bid']):.2f}/{float(r['yes_ask']):.2f} | {r['yes_filled']}/{r['no_filled']} "
          f"| {r['result']} | {float(r['pnl']):+.2f} |" for r in rows]
    open("state/maker.md", "w").write("\n".join(L) + "\n")
    print("\n".join(L[:12]))


def main():
    k = Kalshi.from_env()
    if not k.authed:
        sys.exit("no API key")
    bal = k.balance()
    print(f"balance: {json.dumps(bal)[:200]}")
    m = Maker(k)
    m.run(RUN_MIN)
    summary()


if __name__ == "__main__":
    main()
