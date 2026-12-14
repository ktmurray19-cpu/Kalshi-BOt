"""Scan every market with a Kalshi liquidity reward and estimate what a small resting order would earn.

Kalshi's rule (Liquidity Incentive Program terms, July 2026): once a second, on each side of the
book, walk down from the best bid until Target Size contracts are reached. The Reference Price is
the level where the running total first reaches 1/5 of Target Size. Every qualifying bid scores
DiscountFactor^(ticks below the Reference Price) x size (0 ticks if at or above it). Each side's
scores are normalized to 1; a user's snapshot score is their YES share + NO share (2 in total).
The reward for the period is split by summed snapshot scores. Snapshots where either side falls
short of Target Size pay nobody.

For each rewarded market we read the live order book and estimate, if we rest B dollars at the
Reference Price on the cheaper side: our share, our dollars per day, the cash it ties up, and how
busy the market is (fill risk). Writes state/lip_scan.md and data/lip_scan.json.
"""
import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kalshi import Kalshi, KalshiError, f_or  # noqa: E402
from research.common import ts  # noqa: E402

BUDGET = float(os.environ.get("LIP_BUDGET", "10"))     # dollars per market, one side


def programs(k):
    """Active liquidity-reward programs (filtered server-side: the unfiltered list is mostly old ones)."""
    out, cur = [], None
    while True:
        p = {"limit": 10000, "status": "active", "type": "liquidity"}
        if cur:
            p["cursor"] = cur
        d = k._req("GET", "/incentive_programs", params=p)
        out += d.get("incentive_programs") or []
        cur = d.get("next_cursor")
        if not cur:
            return out


def side_stats(levels, target, df):
    """levels: [(price, size)] bids for one side, any order. Returns (qualifies, ref_price, score_sum, best)."""
    lv = sorted(((float(p), float(s)) for p, s in levels if float(s) > 0), reverse=True)
    if not lv:
        return False, None, 0.0, None
    cum, ref, taken = 0.0, None, []
    for p, s in lv:
        cum += s
        taken.append((p, s))
        if ref is None and cum >= target / 5:
            ref = p
        if cum >= target:
            break
    if cum < target:
        return False, ref, 0.0, lv[0][0]
    score = sum((df ** max(round((ref - p) * 100), 0)) * s for p, s in taken)
    return True, ref, score, lv[0][0]


def books(k, tickers):
    """Order books, 100 per call (Kalshi wants the tickers as repeated query parameters)."""
    out, warned = {}, False
    for i in range(0, len(tickers), 100):
        chunk = tickers[i:i + 100]
        try:
            d = k._req("GET", "/markets/orderbooks", params={"tickers": chunk}, auth=True)
            for b in d.get("orderbooks") or []:
                out[b["ticker"]] = b.get("orderbook_fp") or {}
        except KalshiError as e:
            if not warned:
                print(f"  batch order books failed, falling back to one at a time: {e}")
                warned = True
            for t in chunk:
                try:
                    out[t] = k._req("GET", f"/markets/{t}/orderbook").get("orderbook_fp") or {}
                except KalshiError:
                    pass
    return out


def markets(k, tickers):
    out = {}
    for i in range(0, len(tickers), 100):
        try:
            d = k._req("GET", "/markets", params={"tickers": ",".join(tickers[i:i + 100]), "limit": 100})
            for m in d.get("markets") or []:
                out[m["ticker"]] = m
        except KalshiError:
            pass
    return out


def main():
    k = Kalshi.from_env()
    now = dt.datetime.now(dt.timezone.utc)
    nowiso = now.isoformat()
    act = [p for p in programs(k) if p["start_date"] <= nowiso < p["end_date"]]
    tickers = sorted({p["market_ticker"] for p in act})
    print(f"{len(act)} active rewarded markets")
    B, M = books(k, tickers), markets(k, tickers)
    rows = []
    for p in act:
        t = p["market_ticker"]
        ob, m = B.get(t), M.get(t, {})
        if ob is None:
            continue
        days = max((ts(p["end_date"]) - ts(p["start_date"])) / 86400, 1 / 24)
        per_day = p["period_reward"] / 10000 / days           # reward is in centi-cents
        target = f_or(p.get("target_size_fp"), 0)
        df = p["discount_factor_bps"] / 10000
        yq, yref, ys, ybest = side_stats(ob.get("yes_dollars") or [], target, df)
        nq, nref, ns, nbest = side_stats(ob.get("no_dollars") or [], target, df)
        best = None
        for side, qual, ref, score, other_ok in (("yes", yq, yref, ys, nq), ("no", nq, nref, ns, yq)):
            if not qual or not other_ok or not ref:
                continue
            q = min(BUDGET / ref, target)
            share = q / (score + q)
            usd_day = per_day * share / 2
            cand = {"side": side, "price": ref, "contracts": round(q), "cash": round(q * ref, 2),
                    "share": round(share, 3), "usd_day": round(usd_day, 2), "usd_day_per_cash": round(usd_day / (q * ref), 3)}
            if best is None or cand["usd_day"] > best["usd_day"]:
                best = cand
        rows.append({"ticker": t, "series": p["series_ticker"], "title": (m.get("title") or "")[:70],
                     "sub": (m.get("yes_sub_title") or "")[:40], "reward_day": round(per_day, 2),
                     "target": target, "discount": df, "yes_ok": yq, "no_ok": nq,
                     "close": (m.get("close_time") or "")[:10], "vol24h": f_or(m.get("volume_24h_fp"), 0),
                     "yes_bid": f_or(m.get("yes_bid_dollars"), None), "yes_ask": f_or(m.get("yes_ask_dollars"), None),
                     "best": best, "ends": p["end_date"][:10]})
    os.makedirs("data", exist_ok=True)
    json.dump({"scanned_utc": nowiso, "rows": rows}, open("data/lip_scan.json", "w"))
    paying = [r for r in rows if r["best"]]
    paying.sort(key=lambda r: -r["best"]["usd_day"])
    total_pool = sum(r["reward_day"] for r in rows)
    both = sum(1 for r in rows if r["yes_ok"] and r["no_ok"])
    L = ["# Kalshi liquidity rewards: where a small resting order earns the most", "",
         f"Scanned {nowiso[:16]} UTC. {len(rows)} rewarded markets, about ${total_pool:,.0f}/day in total rewards. "
         f"{both} markets currently have enough resting orders on both sides to pay anyone.", "",
         f"Estimate: rest ${BUDGET:.0f} at the Reference Price on one side, assuming the book stays as it is now.", "",
         "| market | what it asks | pool $/day | side | price | contracts | cash tied up | our share of side | est. $/day | traded last 24h | closes |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in paying[:40]:
        b = r["best"]
        L.append(f"| {r['ticker']} | {r['title']} {r['sub']} | {r['reward_day']:.2f} | {b['side']} | {b['price']:.2f} | "
                 f"{b['contracts']} | ${b['cash']:.2f} | {b['share']:.0%} | ${b['usd_day']:.2f} | {r['vol24h']:.0f} | {r['close']} |")
    crypto = [r for r in rows if r["series"].startswith(("KXBTC", "KXETH", "KXSOL", "KXXRP", "KXDOGE"))]
    L += ["", "## Crypto markets with rewards", "", "| market | what it asks | pool $/day | both sides qualify | est. $/day |", "|---|---|---|---|---|"]
    L += [f"| {r['ticker']} | {r['title']} {r['sub']} | {r['reward_day']:.2f} | {r['yes_ok'] and r['no_ok']} | "
          f"{('$%.2f' % r['best']['usd_day']) if r['best'] else '-'} |" for r in crypto]
    top = paying[:20]
    L += ["", f"If we spread ${BUDGET:.0f} on each of the top 20: about ${sum(r['best']['usd_day'] for r in top):.2f}/day "
          f"before fill losses, tying up ${sum(r['best']['cash'] for r in top):.2f}."]
    open("state/lip_scan.md", "w").write("\n".join(L) + "\n")
    print("\n".join(L[:60]))


if __name__ == "__main__":
    main()
