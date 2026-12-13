"""Sports strategy, PRACTICE MODE ONLY: never places real orders.

Idea: sharp sportsbooks (Pinnacle, Betfair exchange) set very accurate odds. Remove their
margin ("devig") to get a fair win probability, then compare it with Kalshi's price for
the same game. If Kalshi's ask is cheaper than fair by more than the fee plus a buffer,
paper-buy it. Every comparison is logged so review.py can score sharp odds vs Kalshi.

Runs 3 times a day (config.ODDS_FETCH_HOURS_UTC) to stay inside The Odds API free tier.
"""
import csv
import json
import os
import re
import sys
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

import config
import model
from bot import append_csv, equity, f, settle
from kalshi import Kalshi, KalshiError

STATE = Path(__file__).parent / "state"
LEDGER = STATE / "ledger_sports_paper.json"
PREDICTIONS = STATE / "sports_predictions.csv"
TRADES = STATE / "sports_trades.csv"


# --- odds --------------------------------------------------------------------
def fetch_odds(sport_key: str, api_key: str) -> tuple[list[dict], str]:
    r = requests.get(f"{config.ODDS_BASE}/sports/{sport_key}/odds", timeout=20, params={
        "apiKey": api_key, "markets": "h2h", "oddsFormat": "decimal",
        "bookmakers": config.ODDS_BOOKMAKERS})
    remaining = r.headers.get("x-requests-remaining", "?")
    if r.status_code != 200:
        raise RuntimeError(f"odds {sport_key} -> {r.status_code}: {r.text[:200]}")
    return r.json(), remaining


def fair_probs(game: dict) -> tuple[dict[str, float], str] | None:
    """Devigged win probabilities from the first sharp book that has a 2-way line."""
    books = {b["key"]: b for b in game.get("bookmakers", [])}
    for key in config.ODDS_BOOKMAKERS.split(","):
        b = books.get(key)
        if not b:
            continue
        for m in b.get("markets", []):
            if m.get("key") != "h2h":
                continue
            outs = [o for o in m.get("outcomes", []) if o.get("price", 0) > 1.0]
            if len(outs) != 2:
                continue
            implied = {o["name"]: 1.0 / o["price"] for o in outs}
            total = sum(implied.values())
            return {name: p / total for name, p in implied.items()}, key
    return None


# --- team matching -------------------------------------------------------------
def norm(s: str) -> list[str]:
    s = s.lower().replace("&", " and ").replace("saint ", "st ").replace("state", "st")
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return s.split()


def team_matches(kalshi_label: str, full_name: str) -> bool:
    """Kalshi labels are cities/schools ('Cleveland', 'Mississippi St.', 'Los Angeles R');
    odds names are full ('Cleveland Browns', 'Mississippi St Bulldogs', 'Los Angeles Rams')."""
    k, n = norm(kalshi_label), norm(full_name)
    if not k:
        return False
    if len(k) > 1 and len(k[-1]) == 1:            # 'Los Angeles R' -> city + nickname initial
        city, letter = k[:-1], k[-1]
        return n[:len(city)] == city and len(n) > len(city) and n[len(city)].startswith(letter)
    return n[:len(k)] == k


def match_game(markets: list[dict], games: list[dict], start_hint: datetime) -> dict | None:
    labels = [m.get("yes_sub_title", "") for m in markets]
    hits = []
    for g in games:
        commence = datetime.fromisoformat(g["commence_time"].replace("Z", "+00:00"))
        if abs((commence - start_hint).total_seconds()) > 12 * 3600:
            continue
        teams = [g["home_team"], g["away_team"]]
        if all(any(team_matches(lbl, t) for t in teams) for lbl in labels):
            hits.append(g)
    return hits[0] if len(hits) == 1 else None      # ambiguous = skip, never guess


# --- ledger ------------------------------------------------------------------
def load_ledger() -> dict:
    if LEDGER.exists():
        return json.loads(LEDGER.read_text())
    return {"start_bankroll": config.START_BANKROLL, "cash": config.START_BANKROLL,
            "halted": False, "open": [], "closed": []}


def save_ledger(led: dict) -> None:
    STATE.mkdir(exist_ok=True)
    LEDGER.write_text(json.dumps(led, indent=2))


# --- main --------------------------------------------------------------------
def run() -> int:
    now = datetime.now(timezone.utc)
    k = Kalshi.from_env()
    led = load_ledger()
    print(f"[{now:%Y-%m-%d %H:%M}Z] sports PRACTICE mode (no real orders)")
    for note in settle(led, k):
        print("  " + note)
    save_ledger(led)

    api_key = (os.environ.get("ODDS_API_KEY") or "").strip()
    if not api_key:
        print("  ODDS_API_KEY secret not set: settled paper trades only.")
        return 0
    if not (now.hour in config.ODDS_FETCH_HOURS_UTC and now.minute < 30) and not os.environ.get("FORCE_ODDS"):
        print(f"  odds fetched only at {config.ODDS_FETCH_HOURS_UTC} UTC (first half hour); skipping.")
        return 0

    eq = equity(led)
    if led["halted"] or eq < config.HALT_EQUITY:
        led["halted"] = True
        save_ledger(led)
        print(f"  HALTED at ${eq:.2f}")
        return 0

    held = {p["event"] for p in led["open"]}
    cands, logged, matched, unmatched = [], 0, 0, 0
    for series, sport_key in config.SPORTS.items():
        try:
            events = k.open_events(series)
        except KalshiError as e:
            print(f"  {series}: {e}")
            continue
        if not events:
            continue
        try:
            games, remaining = fetch_odds(sport_key, api_key)
        except Exception as e:
            print(f"  {sport_key}: {e}")
            continue
        print(f"  {series}: {len(events)} Kalshi games, {len(games)} odds games, credits left {remaining}")

        for ev in events:
            markets = [m for m in ev.get("markets", []) if m.get("status") == "active"]
            if len(markets) != 2:
                continue
            hint = min(datetime.fromisoformat(m["occurrence_datetime"].replace("Z", "+00:00")) for m in markets)
            g = match_game(markets, games, hint)
            if not g:
                unmatched += 1
                continue
            commence = datetime.fromisoformat(g["commence_time"].replace("Z", "+00:00"))
            if commence <= now + timedelta(minutes=10):
                continue                                  # pre-game only
            fp = fair_probs(g)
            if not fp:
                continue
            probs, book = fp
            matched += 1
            for m in markets:
                team = next(t for t in (g["home_team"], g["away_team"]) if team_matches(m["yes_sub_title"], t))
                q = probs[team]
                yb, ya = f(m.get("yes_bid_dollars")), f(m.get("yes_ask_dollars"))
                mid = (yb + ya) / 2
                append_csv(PREDICTIONS, {
                    "ts_utc": now.isoformat(timespec="seconds"), "series": series, "event": ev["event_ticker"],
                    "ticker": m["ticker"], "team": team, "book": book, "commence_utc": g["commence_time"],
                    "fair_q": round(q, 4), "yes_bid": yb, "yes_ask": ya, "mid": round(mid, 4)})
                logged += 1
                if abs(q - mid) > config.SPORTS_MAX_GAP:
                    continue
                if not (config.PRICE_MIN <= ya <= config.PRICE_MAX):
                    continue
                edge = q - ya - config.FEE_RATE * ya * (1 - ya)
                if edge >= config.SPORTS_MIN_EDGE:
                    cands.append({"event": ev["event_ticker"], "ticker": m["ticker"], "team": team, "q": q,
                                  "price": ya, "size": f(m.get("yes_ask_size_fp")), "edge": edge,
                                  "book": book, "commence": g["commence_time"]})

    print(f"  matched {matched} games ({unmatched} unmatched), logged {logged} prices, "
          f"{len(cands)} with >= {config.SPORTS_MIN_EDGE:.2f} edge")

    placed = 0
    for c in sorted(cands, key=lambda c: c["edge"], reverse=True):
        if c["event"] in held:
            continue
        eq = equity(led)
        room = min(config.MAX_PER_EVENT, config.MAX_EXPOSURE_FRAC * eq - sum(p["cost"] for p in led["open"]),
                   led["cash"])
        if room < 0.05:
            break
        sz = model.size_order(c["q"], c["price"], eq, room, c["size"], min_edge=config.SPORTS_MIN_EDGE)
        if not sz:
            continue
        pos = {"opened_utc": now.isoformat(timespec="seconds"), "mode": "PAPER", "event": c["event"],
               "ticker": c["ticker"], "label": c["team"], "side": "yes", "count": sz.count,
               "price": c["price"], "fee": sz.fee, "cost": sz.cost, "q": round(c["q"], 4),
               "edge": round(sz.edge, 4), "book": c["book"]}
        led["open"].append(pos)
        led["cash"] = round(led["cash"] - sz.cost, 4)
        held.add(c["event"])
        placed += 1
        append_csv(TRADES, dict(pos, commence_utc=c["commence"]))
        print(f"  PAPER: YES {c['ticker']} ({c['team']}) x{sz.count} @ {c['price']:.2f} cost ${sz.cost:.2f} "
              f"fair {c['q']:.1%} ({c['book']}) edge {sz.edge:+.3f}")
    save_ledger(led)
    print(f"  placed {placed} paper trade(s). sports paper equity ${equity(led):.2f}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(run())
    except Exception:
        traceback.print_exc()
        sys.exit(1)
