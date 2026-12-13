"""Proof scorecard. Answers one question: does the model forecast better than Kalshi's prices?

Writes state/review.md (and prints it). Run by the review workflow every 6 hours.

Brier score = mean of (probability - outcome)^2 over settled markets. Lower is better.
The model "works" if its Brier score beats the market's, on enough markets to matter.
"""
import csv
import json
import math
import statistics
from datetime import datetime, timezone
from pathlib import Path

from kalshi import Kalshi

STATE = Path(__file__).parent / "state"


def load_predictions() -> list[dict]:
    p = STATE / "predictions.csv"
    if not p.exists():
        return []
    with p.open() as fh:
        return list(csv.DictReader(fh))


def settled_results(k: Kalshi, events: set[str]) -> tuple[dict, dict]:
    """ticker -> 1/0 outcome, and event -> actual high (deg F)."""
    outcome, actual = {}, {}
    for ev in sorted(events):
        try:
            markets = k.event(ev).get("markets", [])
        except Exception:
            continue
        for m in markets:
            if m.get("result") in ("yes", "no"):
                outcome[m["ticker"]] = 1.0 if m["result"] == "yes" else 0.0
                try:
                    actual[ev] = float(m.get("expiration_value"))
                except (TypeError, ValueError):
                    pass
    return outcome, actual


def ledger_lines(name: str) -> list[str]:
    p = STATE / name
    if not p.exists():
        return []
    led = json.loads(p.read_text())
    closed, open_ = led["closed"], led["open"]
    eq = led["cash"] + sum(x["cost"] for x in open_)
    out = [f"**{name}**: equity ${eq:.2f} (start ${led['start_bankroll']:.2f})"
           + ("  **HALTED**" if led.get("halted") else ""),
           f"- open: {len(open_)} positions, ${sum(x['cost'] for x in open_):.2f} at risk"]
    if closed:
        wins = sum(1 for x in closed if x["pnl"] > 0)
        pnl = sum(x["pnl"] for x in closed)
        out.append(f"- closed: {len(closed)} trades, won {wins}, realised P&L ${pnl:+.2f}")
    return out


def main() -> str:
    now = datetime.now(timezone.utc)
    lines = [f"# Bot review ({now:%Y-%m-%d %H:%M} UTC)", ""]
    for name in ("ledger_live.json", "ledger_paper.json"):
        ll = ledger_lines(name)
        if ll:
            lines += ll + [""]

    preds = load_predictions()
    if not preds:
        lines.append("No predictions logged yet.")
        return "\n".join(lines)

    k = Kalshi.from_env()
    outcome, actual = settled_results(k, {r["event"] for r in preds})
    # Ignore predictions made in a market's last 6 hours: by then the answer is mostly known.
    preds = [r for r in preds if float(r.get("hours_to_close") or 99) >= 6]
    scored = [r for r in preds if r["ticker"] in outcome]
    lines.append(f"## Forecast accuracy: {len(scored)} settled of {len(preds)} predicted markets")
    if len(scored) < 30:
        lines.append(f"Too few settled markets to judge yet (need 30+, ideally 100+).")
    if scored:
        model_b = statistics.mean((float(r["q_yes"]) - outcome[r["ticker"]]) ** 2 for r in scored)
        mkt_b = statistics.mean((float(r["mid"]) - outcome[r["ticker"]]) ** 2 for r in scored)
        lines += [f"- model Brier score:  {model_b:.4f}",
                  f"- market Brier score: {mkt_b:.4f}",
                  f"- verdict: model is {'MORE' if model_b < mkt_b else 'LESS'} accurate than the market"
                  f" ({(mkt_b - model_b) / mkt_b * 100:+.1f}%)" if mkt_b > 0 else "- verdict: n/a"]

        # Where the model disagreed with the market by 10+ points: who was right?
        big = [r for r in scored if abs(float(r["q_yes"]) - float(r["mid"])) >= 0.10]
        if big:
            model_right = sum(1 for r in big
                              if abs(float(r["q_yes"]) - outcome[r["ticker"]])
                              < abs(float(r["mid"]) - outcome[r["ticker"]]))
            lines.append(f"- big disagreements (10+ points): {len(big)}, model closer on {model_right}")

    # Forecast-error calibration, one row per city/day.
    per_event = {}
    for r in preds:
        per_event.setdefault(r["event"], (float(r["mu"]), float(r["sigma"])))
    zs, errs = [], []
    for ev, (mu, sigma) in per_event.items():
        if ev in actual:
            errs.append(actual[ev] - mu)
            zs.append((actual[ev] - mu) / sigma)
    if len(zs) >= 5:
        within = sum(1 for z in zs if abs(z) <= 1) / len(zs)
        lines += ["", f"## Temperature model over {len(zs)} settled city-days",
                  f"- bias (actual - forecast): {statistics.mean(errs):+.2f}F",
                  f"- error spread vs assumed sigma: {statistics.pstdev(zs):.2f} (1.00 = right, >1 = overconfident)",
                  f"- within 1 sigma: {within:.0%} (calibrated = ~68%)"]
    return "\n".join(lines)


if __name__ == "__main__":
    report = main()
    STATE.mkdir(exist_ok=True)
    (STATE / "review.md").write_text(report + "\n")
    print(report)
