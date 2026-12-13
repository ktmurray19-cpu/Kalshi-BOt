"""One run of the weather bot. GitHub Actions calls this every 30 minutes.

1. Settle finished positions in the bot's own ledger.
2. Stop for good if the bot's equity is under the halt line.
3. For every US daily-high market closing within 36h: model the high, price each
   bracket, and buy the single best edge per city/day using quarter Kelly.
"""
import csv
import json
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import config
import model
from kalshi import Kalshi, KalshiError
from learn import Learned
from weather import NWS, climate_day, event_date, station_id

STATE = Path(__file__).parent / "state"
TRADES = STATE / "trades.csv"
PREDICTIONS = STATE / "predictions.csv"
FORECASTS = STATE / "forecasts.csv"
SHADOW = STATE / "shadow_trades.csv"


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def f(x, default=0.0) -> float:
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


# --- ledger -----------------------------------------------------------------
def ledger_path() -> Path:
    return STATE / ("ledger_live.json" if config.LIVE else "ledger_paper.json")


def load_ledger() -> dict:
    p = ledger_path()
    if p.exists():
        return json.loads(p.read_text())
    return {"start_bankroll": config.START_BANKROLL, "cash": config.START_BANKROLL,
            "halted": False, "open": [], "closed": []}


def save_ledger(led: dict) -> None:
    STATE.mkdir(exist_ok=True)
    ledger_path().write_text(json.dumps(led, indent=2))


def equity(led: dict) -> float:
    return led["cash"] + sum(p["cost"] for p in led["open"])


def append_csv(path: Path, row: dict) -> None:
    STATE.mkdir(exist_ok=True)
    new = not path.exists()
    with path.open("a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(row.keys()))
        if new:
            w.writeheader()
        w.writerow(row)


def settle(led: dict, k: Kalshi) -> list[str]:
    notes, still_open = [], []
    for pos in led["open"]:
        try:
            m = k.market(pos["ticker"])
        except KalshiError as e:
            notes.append(f"could not check {pos['ticker']}: {e}")
            still_open.append(pos)
            continue
        res = m.get("result")
        if res in ("yes", "no"):
            yes_value = 1.0 if res == "yes" else 0.0
        elif m.get("status") in ("finalized", "settled") and m.get("settlement_value_dollars"):
            yes_value = f(m["settlement_value_dollars"])
        else:
            still_open.append(pos)
            continue
        per = yes_value if pos["side"] == "yes" else 1.0 - yes_value
        payout = round(per * pos["count"], 4)
        led["cash"] = round(led["cash"] + payout, 4)
        closed = dict(pos, result=res, payout=payout, pnl=round(payout - pos["cost"], 4),
                      closed_utc=now_utc().isoformat(timespec="seconds"))
        led["closed"].append(closed)
        notes.append(f"settled {pos['ticker']} {pos['side']} x{pos['count']}: result={res} pnl={closed['pnl']:+.2f}")
    led["open"] = still_open
    return notes


# --- evaluation ---------------------------------------------------------------
def evaluate_event(ev: dict, nws: NWS, now: datetime, learned: Learned | None = None,
                   forecasts: list | None = None) -> tuple[list[dict], list[dict], str | None]:
    """Returns (trade candidates, snapshot rows, skip reason). Appends one forecast record to `forecasts`."""
    learned = learned or Learned()
    markets = [m for m in ev.get("markets", []) if m.get("status") == "active"
               and m.get("strike_type") in ("between", "greater", "less")]
    if not markets:
        return [], [], "no active markets"
    day = event_date(ev["event_ticker"])
    sid = station_id(markets[0].get("rules_primary", ""))
    if not day or not sid:
        return [], [], "could not parse date/station"
    city_key = f"{sid}-{day.isoformat()}"
    close = min(datetime.fromisoformat(m["close_time"].replace("Z", "+00:00")) for m in markets)
    hours_to_close = (close - now).total_seconds() / 3600
    if not (config.MIN_HOURS_TO_CLOSE <= hours_to_close <= config.MAX_HOURS_TO_CLOSE):
        return [], [], f"closes in {hours_to_close:.1f}h"

    try:
        st = nws.station(sid)
        mu = nws.forecast_high(sid, day, now)
        start, end = climate_day(day, st["tz"])
        obs = nws.observed_max(sid, day, now) if start <= now < end else None
    except Exception as e:  # NWS outage or unknown station: skip, never guess
        return [], [], f"weather data error for {sid}: {e}"
    if mu is None and obs is None:
        return [], [], f"no forecast for {sid} {day}"
    raw_mu = mu
    if mu is not None:
        mu += learned.bias(sid)                     # learned station correction to the NWS forecast
    floor = None
    if obs is not None:
        floor = round(obs) - 1                      # readings are rounded; stay conservative
        mu = max(mu if mu is not None else obs, obs + config.OBS_BUMP)
    hours_left = max((end - now).total_seconds() / 3600, 0.0)
    sigma = learned.sigma(hours_left)
    dist = model.temp_distribution(mu, sigma, floor)

    rows = []
    for m in markets:
        q = model.bracket_prob(dist, m["strike_type"], m.get("floor_strike"), m.get("cap_strike"))
        yb, ya = f(m.get("yes_bid_dollars")), f(m.get("yes_ask_dollars"))
        rows.append({"m": m, "q": q, "yes_bid": yb, "yes_ask": ya, "mid": (yb + ya) / 2,
                     "strike_type": m["strike_type"], "floor_strike": m.get("floor_strike"),
                     "cap_strike": m.get("cap_strike")})

    snap = [{"ts_utc": now.isoformat(timespec="seconds"), "event": ev["event_ticker"], "city_key": city_key,
             "ticker": r["m"]["ticker"], "label": r["m"].get("yes_sub_title", ""), "station": sid,
             "mu": round(mu, 2), "sigma": round(sigma, 2), "obs_floor": floor if floor is not None else "",
             "hours_to_close": round(hours_to_close, 1), "q_yes": round(r["q"], 4),
             "yes_bid": r["yes_bid"], "yes_ask": r["yes_ask"], "mid": round(r["mid"], 4)} for r in rows]

    mkt_mean = model.implied_mean(rows)
    if forecasts is not None:
        forecasts.append({"ts_utc": now.isoformat(timespec="seconds"), "event": ev["event_ticker"],
                          "city_key": city_key, "station": sid, "hours_to_close": round(hours_to_close, 2),
                          "nws_mu": "" if raw_mu is None else round(raw_mu, 2), "mu": round(mu, 2),
                          "sigma": round(sigma, 2), "obs": "" if obs is None else round(obs, 1),
                          "mkt_mean": "" if mkt_mean is None else round(mkt_mean, 2)})

    # Sanity checks: brackets must cover all outcomes, and the market can't be miles away.
    if ev.get("mutually_exclusive"):
        total = sum(r["q"] for r in rows)
        if not 0.97 <= total <= 1.03:
            return [], snap, f"brackets cover {total:.2f} of the distribution"
    model_mean = sum(k * p for k, p in dist.items())
    if mkt_mean is not None and abs(mkt_mean - model_mean) > config.MAX_MODEL_MARKET_GAP:
        return [], snap, f"model {model_mean:.1f}F vs market {mkt_mean:.1f}F: too far apart"

    cands = []
    for r in rows:
        m = r["m"]
        sides = [("yes", r["yes_ask"], f(m.get("yes_ask_size_fp")), r["q"]),
                 ("no", 1.0 - r["yes_bid"] if r["yes_bid"] > 0 else 1.0, f(m.get("yes_bid_size_fp")), 1.0 - r["q"])]
        for side, price, size, q_model in sides:
            if not (config.PRICE_MIN <= price <= config.PRICE_MAX) or size < 1:
                continue
            # Shrink toward the market until the scorecard proves the model is sharper.
            mkt = r["mid"] if side == "yes" else 1.0 - r["mid"]
            w = learned.model_weight
            q = w * q_model + (1 - w) * mkt
            edge = q - price - config.FEE_RATE * price * (1 - price)
            if config.MIN_EDGE <= edge <= config.MAX_EDGE:
                cands.append({"event": ev["event_ticker"], "city_key": city_key, "ticker": m["ticker"], "label": m.get("yes_sub_title", ""),
                              "side": side, "price": round(price, 4), "size": size, "q": q, "edge": edge,
                              "mu": round(mu, 2), "sigma": round(sigma, 2), "floor": floor,
                              "hours_to_close": round(hours_to_close, 1)})
    return cands, snap, None


# --- main -------------------------------------------------------------------
def run() -> int:
    now = now_utc()
    k = Kalshi.from_env()
    nws = NWS()
    led = load_ledger()
    mode = "LIVE" if config.LIVE else "PAPER"
    print(f"[{now:%Y-%m-%d %H:%M}Z] mode={mode}")
    if config.LIVE:
        print("  " + key_shape_report())
    if config.LIVE and not k.authed:
        print("LIVE_TRADING is on but the API key secrets are missing. Nothing done.")
        print(f"  KALSHI_KEY_ID present: {bool(k.key_id)}   KALSHI_PRIVATE_KEY present: {k.key is not None}")
        return 1

    for note in settle(led, k):
        print("  " + note)
    save_ledger(led)

    eq = equity(led)
    print(f"  equity ${eq:.2f}  cash ${led['cash']:.2f}  open positions {len(led['open'])}")
    if led["halted"] or eq < config.HALT_EQUITY:
        if not led["halted"]:
            led["halted"] = True
            led["halted_utc"] = now.isoformat(timespec="seconds")
            save_ledger(led)
        print(f"  HALTED: equity ${eq:.2f} is under ${config.HALT_EQUITY:.2f}. No new trades, ever, until a human resets.")
        return 0

    if config.SPRINT_END and now >= config.SPRINT_END:
        print(f"  sprint ended {config.SPRINT_END:%Y-%m-%d %H:%MZ}: settling only, no new trades")
        save_ledger(led)
        return 0

    account_events = set()
    account_cash = None
    if config.LIVE:
        bal = k.balance()
        account_cash = f(bal.get("balance")) / 100.0
        for p in k.positions():
            if f(p.get("position_fp")) != 0:
                account_events.add(p["ticker"].rsplit("-", 1)[0])
        print(f"  account cash ${account_cash:.2f}, account holds positions in {len(account_events)} events")

    series = [s for s in k.weather_series()
              if s["ticker"].startswith("KXHIGH") and "°C" not in s.get("title", "")]
    learned = Learned.load()
    print(f"  learned: model weight {learned.model_weight}, {len(learned.d.get('bias') or {})} station biases, "
          f"{learned.d.get('graded', 0)} graded forecasts")
    all_cands, snaps, skipped, event_city, forecasts = [], [], 0, {}, []
    for s in series:
        try:
            events = k.open_events(s["ticker"])
        except KalshiError as e:
            print(f"  {s['ticker']}: {e}")
            continue
        for ev in events:
            cands, snap, why = evaluate_event(ev, nws, now, learned, forecasts)
            all_cands += cands
            snaps += snap
            for row in snap:
                event_city[row["event"]] = row["city_key"]
            if why:
                skipped += 1
    print(f"  scanned {len(series)} cities, {len(snaps)} markets priced, {skipped} city-days skipped, "
          f"{len(all_cands)} candidates with >= {config.MIN_EDGE:.2f} edge")

    # Proof log: the model's probability for every market, recorded once (first time priced).
    logged = set()
    if PREDICTIONS.exists():
        with PREDICTIONS.open() as fh:
            logged = {r["ticker"] for r in csv.DictReader(fh)}
    new_preds = [r for r in snaps if r["ticker"] not in logged]
    for row in new_preds:
        append_csv(PREDICTIONS, row)
    for row in forecasts:
        append_csv(FORECASTS, row)
    print(f"  logged {len(new_preds)} new predictions, {len(forecasts)} city forecasts")

    if config.PAUSED:
        seen = set()
        for c in sorted(all_cands, key=lambda c: c["edge"], reverse=True):
            if c["city_key"] in seen:
                continue
            seen.add(c["city_key"])
            append_csv(SHADOW, {"ts_utc": now.isoformat(timespec="seconds"), "event": c["event"],
                                "city_key": c["city_key"], "ticker": c["ticker"], "label": c["label"],
                                "side": c["side"], "price": c["price"], "q": round(c["q"], 4),
                                "edge": round(c["edge"], 4), "mu": c["mu"], "sigma": c["sigma"],
                                "hours_to_close": c["hours_to_close"]})
        print(f"  PAUSED: no orders placed; {len(seen)} would-be trades written to shadow_trades.csv")
        save_ledger(led)
        return 0

    held = {p.get("city_key", p["event"]) for p in led["open"]}
    held |= {event_city.get(e, e) for e in account_events}
    placed = 0
    for c in sorted(all_cands, key=lambda c: c["edge"], reverse=True):
        if c["city_key"] in held or c["event"] in account_events:
            continue                                  # one entry per city/day, never add to it
        eq = equity(led)
        open_cost = sum(p["cost"] for p in led["open"])
        room = min(config.MAX_PER_EVENT, config.MAX_EXPOSURE_FRAC * eq - open_cost, led["cash"])
        if account_cash is not None:
            room = min(room, account_cash)
        if room < 0.05:
            break
        sz = model.size_order(c["q"], c["price"], eq, room, c["size"])
        if not sz:
            continue

        count, fee, cost, status, raw = sz.count, sz.fee, sz.cost, "paper_fill", ""
        if config.LIVE:
            try:
                resp = k.buy(c["ticker"], c["side"], sz.count, c["price"])
            except KalshiError as e:
                print(f"  ORDER FAILED {c['ticker']}: {e}")
                append_csv(TRADES, trade_row(now, mode, c, sz, 0, 0, 0, "error", str(e)[:200]))
                continue
            raw = json.dumps(resp)[:300]
            count = int(f(resp.get("fill_count")))
            if count < 1:
                append_csv(TRADES, trade_row(now, mode, c, sz, 0, 0, 0, "no_fill", raw))
                continue
            yes_px = f(resp.get("average_fill_price"), c["price"] if c["side"] == "yes" else 1 - c["price"])
            px = yes_px if c["side"] == "yes" else 1.0 - yes_px
            fee = model.taker_fee(px, count)
            cost = round(px * count + fee, 4)
            c = dict(c, price=round(px, 4))
            status = "filled"
            account_cash -= cost

        pos = {"opened_utc": now.isoformat(timespec="seconds"), "mode": mode, "event": c["event"],
               "city_key": c["city_key"],
               "ticker": c["ticker"], "label": c["label"], "side": c["side"], "count": count,
               "price": c["price"], "fee": fee, "cost": cost, "q": round(c["q"], 4),
               "edge": round(sz.edge, 4), "mu": c["mu"], "sigma": c["sigma"]}
        led["open"].append(pos)
        led["cash"] = round(led["cash"] - cost, 4)
        save_ledger(led)                              # write immediately: never lose a live fill
        append_csv(TRADES, trade_row(now, mode, c, sz, count, fee, cost, status, raw))
        held.add(c["city_key"])
        placed += 1
        print(f"  {status.upper()}: {c['side'].upper()} {c['ticker']} ({c['label']}) x{count} @ {c['price']:.2f} "
              f"cost ${cost:.2f}  model {c['q']:.0%}  edge {sz.edge:+.3f}  mu {c['mu']}F sd {c['sigma']}")

    save_ledger(led)
    print(f"  placed {placed} trade(s). equity now ${equity(led):.2f}")
    return 0


def key_shape_report() -> str:
    """Describe the API secrets without revealing them, to debug authentication."""
    import os, re
    raw_id = os.environ.get("KALSHI_KEY_ID") or ""
    pem = (os.environ.get("KALSHI_PRIVATE_KEY") or "").strip()
    id_lines = [ln for ln in raw_id.splitlines() if ln.strip()]
    uuid = bool(re.search(r"[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}", raw_id))
    first = pem.splitlines()[0] if pem else ""
    kind = re.sub(r"[^A-Z ]", "", first).strip() if first.startswith("-----BEGIN") else "no BEGIN line"
    return (f"key check: id has {len(id_lines)} non-empty line(s), {len(raw_id.strip())} chars, "
            f"uuid-shaped={uuid}; private key: {len(pem.splitlines())} lines, header='{kind}'")


def trade_row(now, mode, c, sz, count, fee, cost, status, raw) -> dict:
    return {"ts_utc": now.isoformat(timespec="seconds"), "mode": mode, "event": c["event"], "ticker": c["ticker"],
            "label": c["label"], "side": c["side"], "price": c["price"], "count": count, "fee": fee,
            "cost": cost, "model_q": round(c["q"], 4), "edge": round(sz.edge, 4), "kelly_full": round(sz.kelly_full, 4),
            "mu": c["mu"], "sigma": c["sigma"], "obs_floor": c["floor"] if c["floor"] is not None else "",
            "hours_to_close": c["hours_to_close"], "status": status, "raw": raw}


if __name__ == "__main__":
    try:
        sys.exit(run())
    except Exception:
        traceback.print_exc()
        sys.exit(1)
