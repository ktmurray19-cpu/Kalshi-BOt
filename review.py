"""Daily review: how is the bot doing, and is the weather model calibrated?

python review.py            -> prints a report (also used by the daily Claude check-in)
"""
import csv
import json
import math
import statistics
from pathlib import Path

import config
from kalshi import Kalshi

STATE = Path(__file__).parent / "state"


def ledger_report(name: str) -> None:
    p = STATE / name
    if not p.exists():
        return
    led = json.loads(p.read_text())
    closed, open_ = led["closed"], led["open"]
    eq = led["cash"] + sum(x["cost"] for x in open_)
    print(f"== {name}: equity ${eq:.2f} (started ${led['start_bankroll']:.2f})"
          f"{'  HALTED' if led.get('halted') else ''}")
    print(f"   open {len(open_)} (${sum(x['cost'] for x in open_):.2f} at risk), closed {len(closed)}")
    if closed:
        wins = sum(1 for x in closed if x["pnl"] > 0)
        pnl = sum(x["pnl"] for x in closed)
        exp = sum(x["q"] * x["count"] - x["cost"] for x in closed)
        brier = statistics.mean((x["q"] - (1.0 if x["pnl"] > 0 else 0.0)) ** 2 for x in closed)
        print(f"   won {wins}/{len(closed)}  realised P&L ${pnl:+.2f}  (model expected ${exp:+.2f})  Brier {brier:.3f}")


def calibration() -> None:
    """Compare each snapshot's forecast (mu, sigma) to the actual settled high."""
    p = STATE / "snapshots.csv"
    if not p.exists():
        print("== calibration: no snapshots yet (taken once a day at 15:00 UTC)")
        return
    seen = {}
    with p.open() as fh:
        for r in csv.DictReader(fh):
            seen[(r["event"], r["ts_utc"][:10])] = (float(r["mu"]), float(r["sigma"]))
    k = Kalshi()
    zs, errs = [], []
    actual_cache = {}
    for (event, _), (mu, sigma) in seen.items():
        if event not in actual_cache:
            try:
                ms = k.event(event).get("markets", [])
            except Exception:
                actual_cache[event] = None
                continue
            vals = {m.get("expiration_value") for m in ms if m.get("result") in ("yes", "no")}
            vals.discard("")
            vals.discard(None)
            actual_cache[event] = float(vals.pop()) if len(vals) == 1 else None
        actual = actual_cache[event]
        if actual is None:
            continue
        errs.append(actual - mu)
        zs.append((actual - mu) / sigma)
    if len(zs) < 5:
        print(f"== calibration: only {len(zs)} settled forecasts so far; need more before tuning")
        return
    bias = statistics.mean(errs)
    zsd = statistics.pstdev(zs)
    within1 = sum(1 for z in zs if abs(z) <= 1) / len(zs)
    print(f"== calibration over {len(zs)} settled city-days")
    print(f"   bias (actual - forecast): {bias:+.2f}F")
    print(f"   z-score spread: {zsd:.2f} (1.00 = sigma is right; >1 = model overconfident)")
    print(f"   within 1 sigma: {within1:.0%} (a calibrated model gets ~68%)")
    if zsd > 1.2:
        print("   -> raise SIGMA_BASE / SIGMA_PER_HOUR in config.py")
    elif zsd < 0.8:
        print("   -> sigma is too wide; the model is underconfident")
    if abs(bias) > 1.0 and len(zs) >= 20:
        print(f"   -> consider adding a {bias:+.1f}F bias correction")


if __name__ == "__main__":
    print(f"mode setting: {'LIVE' if config.LIVE else 'PAPER'}")
    ledger_report("ledger_paper.json")
    ledger_report("ledger_live.json")
    calibration()
