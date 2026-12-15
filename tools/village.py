"""Write state/village.json: plain-words status of the trading agents for Tighe's Agent village.

Same shape as the village's status.json entries ({last_run, state, note}) plus a money block,
built only from files the bot already keeps in state/. Run at the end of every bot cycle.
Read it from https://raw.githubusercontent.com/ktmurray19-cpu/Kalshi-BOt/main/state/village.json
"""
import csv
import json
import os
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
S = "state"


def load(path, default):
    try:
        return json.load(open(os.path.join(S, path)))
    except (OSError, ValueError):
        return default


def rows(path):
    p = os.path.join(S, path)
    return list(csv.DictReader(open(p))) if os.path.exists(p) else []


def build(now=None):
    now = now or datetime.now(timezone.utc)
    stamp = now.strftime("%Y-%m-%d %H:%M UTC")
    today = now.astimezone(ET).date()

    ledger = load("ledger_live.json", {})
    weather = round(ledger.get("cash", 0) - ledger.get("start_bankroll", 0), 2) if ledger else 0.0

    bets = rows("crypto_live.csv")
    settled = [b for b in bets if b.get("result") in ("yes", "no")]
    crypto = round(sum(float(b["pnl"] or 0) for b in settled), 2)
    wins = sum(1 for b in settled if float(b["pnl"] or 0) > 0)

    def placed(b):
        return (datetime.fromisoformat(b["close_utc"]) - timedelta(minutes=15)).astimezone(ET).date()
    tb = [b for b in settled if placed(b) == today]
    t_pnl = sum(float(b["pnl"] or 0) for b in tb)

    lip = load("lip_orders.json", {"orders": {}, "filled": {}})
    lip_cfg = load("lip_config.json", {})
    resting = lip.get("orders", {})
    reserved = sum(o["count"] * o["price"] for o in resting.values())
    est = sum(o.get("est_usd_day", 0) for o in resting.values())
    lip_lost = sum(f.get("cost", 0) for f in lip.get("filled", {}).values())
    cash = lip.get("balance")

    acct = load("account.json", {})
    if acct:                              # the whole account, including bets placed by hand in the app
        kinds = acct.get("realized_by_kind", {})
        weather, crypto = kinds.get("weather", weather), kinds.get("crypto", crypto)
        cash, t_pnl = acct.get("cash", cash), acct.get("today_pnl", t_pnl)
    earned = round(acct.get("realized_pnl", weather + crypto - lip_lost) if acct else weather + crypto - lip_lost, 2)
    status = {
        "scout": {"last_run": stamp, "state": "ok",
                  "note": f"Watches Bitcoin, Ethereum and Solana 15-minute markets around the clock, and scans "
                          f"5,600 reward-paying markets every 6 hours."},
        "fore": {"last_run": stamp, "state": "warn",
                 "note": f"Crypto formula (coin price vs target, blended 50/50 with Kalshi): {len(settled)} live bets, "
                         f"{wins} won, ${crypto:+.2f}. Too few bets to call it an edge yet. Weather model stays off."},
        "exec": {"last_run": stamp, "state": "ok",
                 "note": f"Live: crypto bets only when the edge beats the fee by 3 cents (max $10 a day, stops at -$5 a day), "
                         f"and {len(resting)} reward orders resting (${reserved:.2f}). Weather is paused."},
        "treas": {"last_run": stamp, "state": "ok",
                  "note": f"Kalshi cash ${cash:.2f}. Settled so far (bot and hand bets): weather ${weather:+.2f}, crypto ${crypto:+.2f}, "
                          f"rewards pending (paid after each weekly period). Today: ${t_pnl:+.2f}."
                  if cash is not None else f"Earned so far: weather ${weather:+.2f}, crypto ${crypto:+.2f}."},
        "skep": {"last_run": stamp, "state": "warn",
                 "note": "Watching the crypto bets: needs about 300 settled bets beating Kalshi by 3%+ before any size-up. "
                         "Reward orders are a test until the first payout lands."},
    }
    money = {"earned": earned, "kalshi_live": earned, "weather": weather, "crypto": crypto,
             "rewards_est_per_day": round(est, 2), "rewards_paid": 0.0, "kalshi_cash": cash,
             "lip_live": bool(lip_cfg.get("live")), "updated": stamp}
    return {"status": status, "money": money}


def main():
    out = build()
    json.dump(out, open(os.path.join(S, "village.json"), "w"), indent=1)
    print(json.dumps(out["money"]))


if __name__ == "__main__":
    main()
