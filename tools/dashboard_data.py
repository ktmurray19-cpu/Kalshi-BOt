"""Build the data files behind the bot's dashboard page from what the bot saved in state/.

Usage: python tools/dashboard_data.py OUT_DIR
Writes OUT_DIR/{status,bankroll,trades,picks,research,learning}.json, each {rows, meta}.
"""
import csv
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE = open(os.path.abspath(__file__)).read()
CITY = {"ATL": "Atlanta", "PHIL": "Philadelphia", "EWR": "Newark", "NY": "New York", "MIA": "Miami",
        "SATX": "San Antonio", "DEN": "Denver", "PHX": "Phoenix", "SFO": "San Francisco", "SEA": "Seattle",
        "AUS": "Austin", "CHI": "Chicago", "LAX": "Los Angeles", "BOS": "Boston", "DC": "Washington DC",
        "DAL": "Dallas", "HOU": "Houston", "LV": "Las Vegas", "MSP": "Minneapolis", "NOLA": "New Orleans",
        "OKC": "Oklahoma City", "MIN": "Minneapolis", "SAN": "San Diego", "SDF": "Louisville",
        "TTN": "Trenton"}

# Results of every test run so far (source: state/*.md in the repo). Return is after fees,
# on trades the test never saw while choosing its settings.
RESEARCH = [
    ("Weather: buy against the crowd's favorite", "Weather highs", "FAIL", 418, -8.1,
     "Kalshi's weather prices beat the public forecasts."),
    ("Weather: price-only rules", "Weather highs", "FAIL", 1784, 0.2, "Almost break-even, below the +3% bar."),
    ("Afternoon thermometer", "Weather highs", "FAIL", 122, -16.7, "Live station readings were already priced in."),
    ("Rain", "Rain", "FAIL", 83, -6.8, "The market's rain odds were more accurate than ours."),
    ("Gas prices", "Gas", "FAIL", 89, -1.4, "Close, but too few bets and a small loss."),
    ("Economic numbers (CPI, Fed)", "Economy", "WATCH", 0, None, "Only about 10 events a year: too few to prove anything."),
    ("Bitcoin / Ethereum hourly", "Crypto", "FAIL", 0, None,
     "First result (+60%) was a data flaw: Kalshi prices were 14 minutes old. Clean data: no edge."),
    ("Bitcoin 15-minute up/down", "Crypto", "FAIL", 289, -6.3,
     "Kalshi's price beat our formula at every minute. 'Down' won more only because crypto fell 40%+."),
    ("Ethereum / Solana 15-minute", "Crypto", "FAIL", 342, 3.1,
     "Ethereum squeaked past +3% once, but it was luck (one good week). Solana failed outright."),
]


def dump(out, name, rows, inputs):
    meta = [{"label": "dashboard_data.py", "value": CODE, "type": "code", "lang": "python"},
            {"label": "Input", "value": ", ".join(inputs)}]
    json.dump({"rows": rows, "meta": meta}, open(os.path.join(out, f"{name}.json"), "w"), indent=1)


def city(event):
    m = re.match(r"KXHIGHT?([A-Z]+)-", event)
    code = m.group(1) if m else event
    return CITY.get(code, code)


def main(out):
    os.makedirs(out, exist_ok=True)
    st = os.path.join(ROOT, "state")
    led = json.load(open(os.path.join(st, "ledger_live.json")))
    closed = sorted(led["closed"], key=lambda t: t["closed_utc"])
    picks = list(csv.DictReader(open(os.path.join(st, "shadow_trades.csv"))))
    learned = json.load(open(os.path.join(st, "learned.json")))
    md = open(os.path.join(st, "learned.md")).read()
    m = re.search(r"model RMSE ([\d.]+)F vs market RMSE ([\d.]+)F over (\d+) city-days", md)

    cash = led["start_bankroll"]
    bank = [{"step": 0, "time": closed[0]["opened_utc"] if closed else None, "cash": cash, "label": "Start"}]
    trades = []
    for i, t in enumerate(closed, 1):
        cash = round(cash + t["pnl"], 2)
        won = t["pnl"] > 0
        bank.append({"step": i, "time": t["closed_utc"], "cash": cash, "label": f"{city(t['event'])} {t['label']}"})
        trades.append({"id": i, "city": city(t["event"]), "bet": f"{t['label']} will NOT happen" if t["side"] == "no"
                       else f"{t['label']} will happen", "price_cents": round(t["price"] * 100),
                       "contracts": t["count"], "cost": t["cost"], "outcome": "Won" if won else "Lost",
                       "pnl": t["pnl"], "settled": t["closed_utc"]})
    dump(out, "bankroll", bank, ["state/ledger_live.json"])
    dump(out, "trades", trades, ["state/ledger_live.json"])

    seen, recent = set(), []
    for p in reversed(picks):
        if p["city_key"] in seen:
            continue
        seen.add(p["city_key"])
        recent.append({"time": p["ts_utc"], "city": city(p["event"]),
                       "bet": f"{p['label']} will NOT happen" if p["side"] == "no" else f"{p['label']} will happen",
                       "price_cents": round(float(p["price"]) * 100), "bot_chance": round(float(p["q"]) * 100),
                       "edge_cents": round(float(p["edge"]) * 100, 1)})
        if len(recent) >= 10:
            break
    dump(out, "picks", recent, ["state/shadow_trades.csv"])

    dump(out, "research", [{"test": a, "area": b, "verdict": c, "trades": d, "return_pct": e, "note": f}
                           for a, b, c, d, e, f in RESEARCH], ["state/*.md"])
    dump(out, "learning", [{"graded": learned["graded"], "model_error_f": float(m.group(1)) if m else None,
                            "market_error_f": float(m.group(2)) if m else None,
                            "city_days": int(m.group(3)) if m else None,
                            "model_weight_pct": round(learned["model_weight"] * 100)}],
         ["state/learned.json", "state/learned.md"])
    dump(out, "status", [{"mode": "Paused", "start": led["start_bankroll"], "cash": round(led["cash"], 2),
                          "profit": round(led["cash"] - led["start_bankroll"], 2),
                          "open_bets": len(led["open"]), "settled_bets": len(closed),
                          "wins": sum(1 for t in closed if t["pnl"] > 0),
                          "practice_picks": len(picks), "last_run": picks[-1]["ts_utc"] if picks else None}],
         ["state/ledger_live.json", "state/shadow_trades.csv"])


if __name__ == "__main__":
    main(sys.argv[1])
