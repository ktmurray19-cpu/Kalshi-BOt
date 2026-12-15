"""Live, tiny-money test of Kalshi's Liquidity Incentive Program (paid to leave waiting orders).

Runs once per bot cycle (every 30 minutes). Each run:
  1. checks our tracked resting orders: filled? cancelled? expired?
  2. reads every rewarded market's book (with our own orders taken out) and finds the
     Reference Price on each side, following Kalshi's published scoring rule
  3. keeps up to MAX_MARKETS markets with the best estimated $/day, on the cheap side only
     (rewards count contracts, so a 1-cent bid scores 50x a 50-cent bid for the same cash)
  4. cancels orders that are no longer at the right price or in a market we no longer want,
     then places post-only, good-till-cancelled orders that also expire on their own
     (at the program end, or a day before the market closes) in case the bot stops running

Risk: if an order fills we own cheap contracts that usually expire worthless, so each market
can lose up to PER_MARKET dollars. A market that fills once is not quoted again.

Settings live in state/lip_config.json so they can be changed with a commit. "live": false
means plan only: nothing is sent to Kalshi.
Writes state/lip_orders.json (tracking), state/lip_log.csv (every action), state/lip.md (report).
"""
import csv
import datetime as dt
import json
import math
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kalshi import Kalshi, KalshiError, f_or  # noqa: E402
from research.common import ts  # noqa: E402
from research.lip_scan import books, markets, programs, side_stats  # noqa: E402

CFG_PATH, ORDERS_PATH, LOG_PATH, MD_PATH = ("state/lip_config.json", "state/lip_orders.json",
                                             "state/lip_log.csv", "state/lip.md")
FULL_SCAN_HOURS = 6         # read every rewarded book this often; in between, only the shortlist
SHORTLIST = 60
DEFAULT_CFG = {"live": False, "total_budget": 15.0, "per_market": 5.0, "max_markets": 3,
               "min_usd_day": 1.0, "max_price": 0.25, "min_hours_to_close": 72,
               "min_hours_to_program_end": 2, "exclude_series": []}
LOG_FIELDS = ["utc", "action", "ticker", "side", "price", "count", "est_usd_day", "note"]


def load_json(path, default):
    try:
        return json.load(open(path))
    except (OSError, ValueError):
        return default


def log(action, ticker, side="", price="", count="", est="", note=""):
    os.makedirs("state", exist_ok=True)
    new = not os.path.exists(LOG_PATH)
    with open(LOG_PATH, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        if new:
            w.writeheader()
        w.writerow({"utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "action": action,
                    "ticker": ticker, "side": side, "price": price, "count": count, "est_usd_day": est, "note": note})
    print(f"  {action} {ticker} {side} {price} x{count} {note}")


def without_ours(levels, ours):
    """Remove our own resting size from one side of the book. ours: {price: size}."""
    agg = {}
    for p, s in levels:
        agg[round(float(p), 2)] = agg.get(round(float(p), 2), 0.0) + float(s)
    return [(p, s - ours.get(p, 0)) for p, s in agg.items() if s - ours.get(p, 0) > 1e-9]


def plan(progs, B, M, tracked, cfg, now, banned):
    """Best candidate per market: {ticker: {...}} sorted by est $/day, before budget limits."""
    cands = []
    for p in progs:
        t = p["market_ticker"]
        ob, m = B.get(t), M.get(t)
        if ob is None or not m or t in banned:
            continue
        if p["series_ticker"] in cfg["exclude_series"] or m.get("status") not in (None, "active", "open"):
            continue
        close = ts(m["close_time"]) if m.get("close_time") else 0
        pend = ts(p["end_date"])
        if close - now < cfg["min_hours_to_close"] * 3600 or pend - now < cfg["min_hours_to_program_end"] * 3600:
            continue
        days = max((pend - ts(p["start_date"])) / 86400, 1 / 24)
        per_day = p["period_reward"] / 10000 / days
        target = f_or(p.get("target_size_fp"), 0)
        df = p["discount_factor_bps"] / 10000
        mine = tracked.get(t)
        sides = {}
        for side in ("yes", "no"):
            ours = {round(mine["price"], 2): mine["count"]} if mine and mine["side"] == side else {}
            sides[side] = side_stats(without_ours(ob.get(f"{side}_dollars") or [], ours), target, df)
        best = None
        for side, other in (("yes", "no"), ("no", "yes")):
            qual, ref, score, top = sides[side]
            if not qual or not sides[other][0] or not ref or ref > cfg["max_price"]:
                continue
            q = math.floor(min(cfg["per_market"] / ref, target))
            if q < 1:
                continue
            share = q / (score + q)
            usd = per_day * share / 2
            c = {"ticker": t, "side": side, "price": round(ref, 2), "count": q, "cash": round(q * ref, 2),
                 "share": round(share, 3), "est_usd_day": round(usd, 2), "pool_day": round(per_day, 2),
                 "expire": int(min(pend, close - 86400)), "title": (m.get("title") or "")[:60],
                 "sub": (m.get("yes_sub_title") or "")[:30], "close": m.get("close_time", "")[:10]}
            if best is None or c["est_usd_day"] > best["est_usd_day"]:
                best = c
        if best and best["est_usd_day"] >= cfg["min_usd_day"]:
            cands.append(best)
    cands.sort(key=lambda c: -c["est_usd_day"])
    return cands


def choose(cands, cfg, cash_free):
    picked, spent = [], 0.0
    for c in cands:
        if len(picked) >= cfg["max_markets"]:
            break
        if spent + c["cash"] > min(cfg["total_budget"], cash_free) + 1e-9:
            continue
        picked.append(c)
        spent += c["cash"]
    return picked


def place(k, c):
    book_side, px = ("bid", c["price"]) if c["side"] == "yes" else ("ask", 1 - c["price"])
    body = {"ticker": c["ticker"], "client_order_id": f"lip-{uuid.uuid4().hex[:20]}", "side": book_side,
            "count": str(c["count"]), "price": f"{px:.4f}", "time_in_force": "good_till_canceled",
            "expiration_time": c["expire"], "post_only": True, "self_trade_prevention_type": "taker_at_cross"}
    r = k._req("POST", "/portfolio/events/orders", body=body, auth=True)
    return r.get("order_id")


def cancel(k, oid):
    try:
        k._req("DELETE", f"/portfolio/events/orders/{oid}", auth=True)
    except KalshiError as e:
        print(f"  cancel failed {oid}: {e}")


def run(k, cfg, now=None):
    now = now or dt.datetime.now(dt.timezone.utc).timestamp()
    live = bool(cfg.get("live"))
    st = load_json(ORDERS_PATH, {"orders": {}, "filled": {}})
    tracked, filled = st["orders"], st["filled"]

    # 1. what happened to our resting orders since last run
    for t, o in list(tracked.items()):
        if not live:
            break
        try:
            d = k._req("GET", f"/portfolio/orders/{o['order_id']}", auth=True).get("order") or {}
        except KalshiError as e:
            print(f"  status check failed {t}: {e}")
            continue
        got = f_or(d.get("fill_count_fp"), 0)
        if got > o.get("filled", 0):
            new = got - o.get("filled", 0)
            o["filled"] = got
            f = filled.setdefault(t, {"side": o["side"], "count": 0, "cost": 0.0})
            f["count"] += new
            f["cost"] = round(f["cost"] + new * o["price"], 4)
            log("FILLED", t, o["side"], o["price"], new, note="we now hold these contracts until the market settles")
        if d.get("status") != "resting":
            log("GONE", t, o["side"], o["price"], o["count"], note=d.get("status", "?"))
            tracked.pop(t)

    # 2. read the rewarded books
    nowiso = dt.datetime.fromtimestamp(now, dt.timezone.utc).isoformat()
    progs = [p for p in programs(k) if p["start_date"] <= nowiso < p["end_date"]]
    full = now - st.get("full_scan_ts", 0) > FULL_SCAN_HOURS * 3600 or not st.get("shortlist")
    if full:
        tickers = sorted({p["market_ticker"] for p in progs})
    else:
        keep = set(st["shortlist"]) | set(tracked)
        progs = [p for p in progs if p["market_ticker"] in keep]
        tickers = sorted({p["market_ticker"] for p in progs})
    print(f"{'full scan' if full else 'shortlist'}: {len(tickers)} markets")
    B, M = books(k, tickers), markets(k, tickers)
    cash = f_or(k._req("GET", "/portfolio/balance", auth=True).get("balance"), 0) / 100 if live else cfg["total_budget"]
    held = sum(o["count"] * o["price"] for o in tracked.values())       # cash already reserved by our orders
    # once an order fills, stay out of that market and every other market in the same event
    banned_events = {t.rsplit("-", 1)[0] for t in filled}
    banned = set(filled) | {p["market_ticker"] for p in progs if p["market_ticker"].rsplit("-", 1)[0] in banned_events}
    cands = plan(progs, B, M, tracked, cfg, now, banned=banned)
    # filled contracts use up the budget too: without this, every fill freed room for $10 of new orders
    sunk = sum(f["cost"] for f in filled.values())
    left = max(0.0, cfg["total_budget"] - sunk)
    print(f"budget ${cfg['total_budget']:.2f}, already in filled contracts ${sunk:.2f}, left for orders ${left:.2f}")
    picked = choose(cands, {**cfg, "total_budget": left}, cash + held)
    if full:
        st["full_scan_ts"] = now
        st["shortlist"] = [c["ticker"] for c in cands[:SHORTLIST]]
    want = {c["ticker"]: c for c in picked}

    # 3. cancel what we no longer want or what sits at the wrong price
    for t, o in list(tracked.items()):
        c = want.get(t)
        if c and c["side"] == o["side"] and abs(c["price"] - o["price"]) < 0.005 and c["count"] == o["count"]:
            continue
        if live:
            cancel(k, o["order_id"])
        log("CANCEL", t, o["side"], o["price"], o["count"], note="no longer best" if not c else "price moved")
        tracked.pop(t)

    # 4. place the new ones
    for t, c in want.items():
        if t in tracked:
            tracked[t]["est_usd_day"] = c["est_usd_day"]
            continue
        oid = None
        if live:
            try:
                oid = place(k, c)
            except KalshiError as e:
                log("REJECTED", t, c["side"], c["price"], c["count"], c["est_usd_day"], str(e)[:120])
                continue
        log("PLACE" if live else "PLAN", t, c["side"], c["price"], c["count"], c["est_usd_day"])
        if live and oid:
            tracked[t] = {"order_id": oid, "side": c["side"], "price": c["price"], "count": c["count"],
                          "filled": 0, "placed_utc": nowiso[:19], "est_usd_day": c["est_usd_day"], "expire": c["expire"]}

    st["last_run"] = nowiso[:19]
    st["balance"] = round(cash, 2)
    os.makedirs("state", exist_ok=True)
    json.dump(st, open(ORDERS_PATH, "w"), indent=1)
    report(st, picked, cands, live)
    return st, picked


def report(st, picked, cands, live):
    L = ["# Getting paid to leave waiting orders (Kalshi liquidity rewards)", "",
         f"Last run {st['last_run']} UTC. Mode: {'LIVE' if live else 'plan only, no orders sent'}. "
         f"Cash on Kalshi: ${st['balance']:.2f}.", "",
         f"- orders resting now: {len(st['orders'])}, cash reserved ${sum(o['count'] * o['price'] for o in st['orders'].values()):.2f}",
         f"- estimated rewards if the books stay as they are: ${sum(o.get('est_usd_day', 0) for o in st['orders'].values()):.2f}/day",
         f"- markets where an order filled (we hold contracts, and stop quoting there): {len(st['filled'])}, "
         f"cost ${sum(f['cost'] for f in st['filled'].values()):.2f}",
         "- rewards are paid by Kalshi after each program period ends (usually weekly), only if our share is $1 or more", "",
         "| market | what it asks | side | price | contracts | cash | our share | est. $/day | closes |",
         "|---|---|---|---|---|---|---|---|---|"]
    L += [f"| {c['ticker']} | {c['title']} {c['sub']} | {c['side']} | {c['price']:.2f} | {c['count']} | ${c['cash']:.2f} "
          f"| {c['share']:.0%} | ${c['est_usd_day']:.2f} | {c['close']} |" for c in picked]
    L += ["", "Next best candidates:", ""]
    L += [f"- {c['ticker']} {c['side']} @ {c['price']:.2f}: ${c['est_usd_day']:.2f}/day" for c in cands[len(picked):len(picked) + 8]]
    if st["filled"]:
        L += ["", "Filled (held to settlement):", ""]
        L += [f"- {t}: {f['count']:.0f} {f['side'].upper()} for ${f['cost']:.2f}" for t, f in st["filled"].items()]
    open(MD_PATH, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    cfg = {**DEFAULT_CFG, **load_json(CFG_PATH, {})}
    k = Kalshi.from_env()
    if cfg["live"] and not k.authed:
        sys.exit("no API key")
    run(k, cfg)


if __name__ == "__main__":
    main()
