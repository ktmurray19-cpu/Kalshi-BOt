"""The bot's learning loop. Runs before every trading run.

Every run, bot.py logs one forecast per city-day to state/forecasts.csv: the raw NWS high,
the forecast it used, what has been observed so far, and the market's implied high.
Once a day settles, Kalshi publishes the official high. This script grades every logged
forecast against it and rewrites state/learned.json, which bot.py reads:

  bias[station]     NWS tends to run hot or cold at some stations: add this to its forecast
  sigma[bucket]     how wrong the forecast it used really is, by hours left in the day
  model_weight      how much to trust the model vs the market price, from who was closer

Every number is shrunk toward the hand-set default until there is enough data, and clamped,
so a few odd days can't swing the bot.
"""
import csv
import json
import math
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import config
from kalshi import Kalshi, KalshiError, f_or

STATE = Path(__file__).parent / "state"
FORECASTS = STATE / "forecasts.csv"
PREDICTIONS = STATE / "predictions.csv"
ACTUALS = STATE / "actuals.json"
LEARNED = STATE / "learned.json"
REPORT = STATE / "learned.md"

BUCKETS = [(0, 6), (6, 12), (12, 24), (24, 48)]   # hours left until the market closes
BIAS_PRIOR_DAYS = 5      # shrink a station's bias toward 0 as if it had this many zero-error days
SIGMA_PRIOR_N = 30       # shrink each sigma toward the default as if it had this many default errors
MAX_BIAS = 4.0
WEIGHT_RANGE = (0.2, 0.7)
MIN_DAYS_FOR_WEIGHT = 20


def bucket_of(hours: float) -> int:
    for i, (lo, hi) in enumerate(BUCKETS):
        if lo <= hours < hi:
            return i
    return len(BUCKETS) - 1


def default_sigma(i: int) -> float:
    from model import sigma_for
    lo, hi = BUCKETS[i]
    return sigma_for((lo + hi) / 2)


# --- what the bot reads ---------------------------------------------------------
class Learned:
    def __init__(self, d: dict | None = None):
        d = d or {}
        self.d = d
        self._bias = d.get("bias") or {}
        self._sigma = d.get("sigma") or {}
        self.model_weight = float(d.get("model_weight", config.MODEL_WEIGHT))

    @classmethod
    def load(cls) -> "Learned":
        try:
            return cls(json.loads(LEARNED.read_text()))
        except (OSError, ValueError):
            return cls()

    def bias(self, station: str) -> float:
        return float(self._bias.get(station, 0.0))

    def sigma(self, hours_left: float) -> float:
        from model import sigma_for
        base = sigma_for(hours_left)
        s = self._sigma.get(str(bucket_of(hours_left)))
        if s is None:
            return base
        # learned value is a scale on the default curve, so it still widens with time
        return min(max(base * float(s), config.SIGMA_MIN), config.SIGMA_MAX)


# --- grading ---------------------------------------------------------------------
def read_rows() -> list[dict]:
    rows = []
    if FORECASTS.exists():
        with FORECASTS.open() as fh:
            for r in csv.DictReader(fh):
                rows.append({"event": r["event"], "station": r["station"], "h": f_or(r["hours_to_close"], None),
                             "raw": f_or(r["nws_mu"], None), "used": f_or(r["mu"], None),
                             "mkt": f_or(r["mkt_mean"], None), "obs": f_or(r["obs"], None)})
    # Seed from the older per-market log (first sighting of each market, before forecasts.csv existed).
    if PREDICTIONS.exists():
        seen = {r["event"] for r in rows}
        first = {}
        with PREDICTIONS.open() as fh:
            for r in csv.DictReader(fh):
                if r["event"] not in seen and r["event"] not in first:
                    first[r["event"]] = r
        for ev, r in first.items():
            rows.append({"event": ev, "station": r["station"], "h": f_or(r["hours_to_close"], None),
                         "raw": None, "used": f_or(r["mu"], None), "mkt": None,
                         "obs": f_or(r["obs_floor"], None)})
    return [r for r in rows if r["h"] is not None and r["used"] is not None]


def fetch_actuals(k: Kalshi, events: set[str]) -> dict:
    from weather import event_date
    actual = json.loads(ACTUALS.read_text()) if ACTUALS.exists() else {}
    today = datetime.now(timezone.utc).date()
    # a day's official high is out the next morning; don't ask about days still in play
    done = {e for e in events if e not in actual and (d := event_date(e)) and (today - d).days >= 1}
    for ev in sorted(done):
        try:
            ms = k._req("GET", "/markets", params={"event_ticker": ev}).get("markets") or []
        except KalshiError:
            continue
        vals = [f_or(m.get("expiration_value"), None) for m in ms if m.get("result") in ("yes", "no")]
        vals = [v for v in vals if v is not None]
        if vals:
            actual[ev] = vals[0]
    ACTUALS.write_text(json.dumps(actual, indent=0, sort_keys=True))
    return actual


def fit(rows: list[dict], actual: dict) -> tuple[dict, list[str]]:
    graded = [dict(r, y=actual[r["event"]]) for r in rows if r["event"] in actual]
    notes = [f"graded {len(graded)} forecasts over {len({r['event'] for r in graded})} settled city-days"]

    # 1. Station bias: raw NWS error, one number per city-day (average of its >=12h-out forecasts).
    per_day = defaultdict(list)
    for r in graded:
        if r["raw"] is not None and r["h"] >= 12:
            per_day[(r["station"], r["event"])].append(r["y"] - r["raw"])
    by_station = defaultdict(list)
    for (stn, _), errs in per_day.items():
        by_station[stn].append(sum(errs) / len(errs))
    bias = {}
    for stn, errs in by_station.items():
        b = sum(errs) / (len(errs) + BIAS_PRIOR_DAYS)
        bias[stn] = round(max(-MAX_BIAS, min(MAX_BIAS, b)), 2)

    # 2. Sigma scale per bucket: spread of (actual - forecast used), relative to the default curve.
    from model import sigma_for
    sq, n = defaultdict(float), defaultdict(int)
    for r in graded:
        i = bucket_of(r["h"])
        z = (r["y"] - r["used"]) / sigma_for(r["h"])
        sq[i] += z * z
        n[i] += 1
    sigma = {}
    for i in range(len(BUCKETS)):
        if n[i] == 0:
            continue
        # posterior mean of z^2 with a prior of SIGMA_PRIOR_N observations at 1.0
        scale = math.sqrt((sq[i] + SIGMA_PRIOR_N) / (n[i] + SIGMA_PRIOR_N))
        sigma[str(i)] = round(min(max(scale, 0.5), 2.0), 3)

    # 3. Model weight: who was closer to the real high, the model or the market?
    days = defaultdict(lambda: [0.0, 0.0, 0])
    for r in graded:
        if r["mkt"] is not None:
            d = days[r["event"]]
            d[0] += (r["y"] - r["used"]) ** 2
            d[1] += (r["y"] - r["mkt"]) ** 2
            d[2] += 1
    weight = config.MODEL_WEIGHT
    if len(days) >= MIN_DAYS_FOR_WEIGHT:
        mse_model = sum(d[0] / d[2] for d in days.values()) / len(days)
        mse_mkt = sum(d[1] / d[2] for d in days.values()) / len(days)
        weight = mse_mkt / (mse_model + mse_mkt) if mse_model + mse_mkt > 0 else weight
        weight = round(min(max(weight, WEIGHT_RANGE[0]), WEIGHT_RANGE[1]), 3)
        notes.append(f"model RMSE {math.sqrt(mse_model):.2f}F vs market RMSE {math.sqrt(mse_mkt):.2f}F "
                     f"over {len(days)} city-days -> model weight {weight}")
    else:
        notes.append(f"{len(days)} city-days with market comparison (need {MIN_DAYS_FOR_WEIGHT}); "
                     f"model weight stays {weight}")
    out = {"updated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "graded": len(graded), "bias": bias, "sigma": sigma, "sigma_n": {str(i): n[i] for i in n},
           "model_weight": weight}
    return out, notes


def report(learned: dict, notes: list[str]) -> str:
    L = ["# What the bot has learned", "", f"Updated {learned['updated_utc']}", ""] + [f"- {n}" for n in notes]
    L += ["", "## Forecast spread by hours left (1.00 = hand-set default)", "", "| hours left | forecasts | scale |", "|---|---|---|"]
    for i, (lo, hi) in enumerate(BUCKETS):
        L.append(f"| {lo}-{hi} | {learned['sigma_n'].get(str(i), 0)} | {learned['sigma'].get(str(i), 1.0)} |")
    L += ["", "## NWS bias by station (°F added to the NWS forecast)", "", "| station | bias |", "|---|---|"]
    for stn, b in sorted(learned["bias"].items(), key=lambda kv: -abs(kv[1])):
        L.append(f"| {stn} | {b:+.2f} |")
    return "\n".join(L) + "\n"


def main():
    rows = read_rows()
    if not rows:
        print("learn: no forecasts logged yet")
        return
    k = Kalshi.from_env()
    now = datetime.now(timezone.utc)
    actual = fetch_actuals(k, {r["event"] for r in rows})
    learned, notes = fit(rows, actual)
    LEARNED.write_text(json.dumps(learned, indent=1, sort_keys=True))
    REPORT.write_text(report(learned, notes))
    print(f"learn [{now:%H:%M}Z]: " + "; ".join(notes))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:   # learning must never stop trading
        print(f"learn failed: {e}")
