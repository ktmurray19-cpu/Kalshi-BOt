"""Read the whole Kalshi account (every shard): settled bets, open positions, cash.

This sees everything, including bets Tighe places by hand in the app, so totals no longer
depend on the bot's own logs. Writes state/account.json (totals) and state/account.csv
(one row per settled market). Run every bot cycle.
"""
import csv
import json
import os
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kalshi import Kalshi, KalshiError, f_or  # noqa: E402

ET = ZoneInfo("America/New_York")
SHARDS = [None, 1, 2, 3]          # None = the default listing; the rest catch shard-only markets
START = "2026-12-12"              # the bot went live Dec 12 (Eastern); earlier hand bets are listed but not counted


def kind(ticker):
    t = ticker.upper()
    if t.startswith(("KXBTC", "KXETH", "KXSOL", "KXXRP", "KXDOGE")):
        return "crypto"
    if t.startswith(("KXHIGH", "KXLOW", "KXRAIN")):
        return "weather"
    if t.startswith(("KXNFL", "KXNBA", "KXNHL", "KXMLB", "KXNCAA", "KXATP", "KXWTA")):
        return "sports"
    return "other"


def pages(k, path, key, params):
    out, cur = [], None
    while True:
        p = dict(params, limit=200)
        if cur:
            p["cursor"] = cur
        d = k._req("GET", path, params=p, auth=True)
        out += d.get(key) or []
        cur = d.get("cursor")
        if not cur:
            return out


def settlements(k):
    seen, out = set(), []
    for shard in SHARDS:
        try:
            rows = pages(k, "/portfolio/settlements", "settlements", {} if shard is None else {"exchange_index": shard})
        except KalshiError as e:
            print(f"  settlements shard {shard}: {e}")
            continue
        for s in rows:
            key = (s.get("ticker"), s.get("settled_time"))
            if key not in seen:
                seen.add(key)
                out.append(s)
    return out


def row(s):
    cost = f_or(s.get("yes_total_cost_dollars"), 0) + f_or(s.get("no_total_cost_dollars"), 0)
    rev = f_or(s.get("revenue_dollars"), f_or(s.get("revenue"), 0) / 100)
    fee = f_or(s.get("fee_cost"), 0)
    when = s.get("settled_time") or ""
    day = datetime.fromisoformat(when.replace("Z", "+00:00")).astimezone(ET).date().isoformat() if when else ""
    return {"settled_et_day": day, "ticker": s.get("ticker"), "kind": kind(s.get("ticker") or ""),
            "result": s.get("market_result"), "yes": f_or(s.get("yes_count_fp"), 0), "no": f_or(s.get("no_count_fp"), 0),
            "cost": round(cost, 4), "revenue": round(rev, 4), "fee": round(fee, 4), "pnl": round(rev - cost - fee, 4)}


def main():
    k = Kalshi.from_env()
    if not k.authed:
        sys.exit("no API key")
    rows = sorted((row(s) for s in settlements(k)), key=lambda r: r["settled_et_day"])
    today = datetime.now(ET).date().isoformat()
    by = {}
    for r in rows:
        if r["settled_et_day"] >= START:
            by[r["kind"]] = round(by.get(r["kind"], 0) + r["pnl"], 2)
    bal = k._req("GET", "/portfolio/balance", auth=True)
    try:
        pos = k.positions()
    except KalshiError:
        pos = []
    open_pos = [{"ticker": p.get("ticker"), "position": f_or(p.get("position_fp") or p.get("position"), 0),
                 "exposure": f_or(p.get("market_exposure_dollars"), 0)} for p in pos]
    out = {"updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
           "cash": round(f_or(bal.get("balance"), 0) / 100, 2),
           "portfolio_value": round(f_or(bal.get("portfolio_value"), 0) / 100, 2),
           "settled_bets": len(rows),
           "since": START,
           "realized_pnl": round(sum(r["pnl"] for r in rows if r["settled_et_day"] >= START), 2),
           "realized_before_start": round(sum(r["pnl"] for r in rows if r["settled_et_day"] < START), 2),
           "realized_by_kind": by,
           "today_et": today,
           "today_pnl": round(sum(r["pnl"] for r in rows if r["settled_et_day"] == today), 2),
           "open_positions": open_pos}
    os.makedirs("state", exist_ok=True)
    json.dump(out, open("state/account.json", "w"), indent=1)
    with open("state/account.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(row({}).keys()) if not rows else list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(json.dumps({k2: v for k2, v in out.items() if k2 != "open_positions"}))


if __name__ == "__main__":
    main()
