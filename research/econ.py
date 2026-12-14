"""Economic-release markets (CPI inflation, Fed decisions): are Kalshi's prices accurate?

These settle about once a month, so a year gives ~12 events per series: too few for a
walk-forward test. This reports how well-calibrated the market was 1 day and 1 week before
each release, and what blindly fading or following the favourite would have earned.
Writes state/research_econ.md.
"""
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from research.common import book_at, calibration, cost_of, load, ts  # noqa: E402

SERIES = ["KXCPIYOY", "KXCPICOREYOY", "KXECONSTATCPIYOY", "KXFEDDECISION"]


def main():
    L = ["# Economic releases: how accurate are Kalshi's prices?", ""]
    for s in SERIES:
        data = load(s)
        if not data:
            L += [f"## {s}", "", "No history downloaded.", ""]
            continue
        events = 0
        cal = {24: [], 168: []}
        fav = defaultdict(lambda: [0.0, 0.0, 0])
        for ev, d in data.items():
            got = False
            for m in d["markets"]:
                close = ts(m["close_time"])
                won = m["result"] == "yes"
                for h in cal:
                    c = book_at(d["candles"].get(m["ticker"]), close - h * 3600, max_age=12 * 3600)
                    if not c or c[2] - c[1] > 0.10:
                        continue
                    mid = (c[1] + c[2]) / 2
                    cal[h].append((mid, won))
                    got = True
                    if 0.6 <= mid <= 0.95:              # the favourite side of a contested market
                        cost = cost_of(c[2])
                        fav[h][0] += (1.0 if won else 0.0) - cost
                        fav[h][1] += cost
                        fav[h][2] += 1
            events += got
        L += [f"## {s}", "", f"{events} settled events with prices.", ""]
        for h, pts in cal.items():
            if not pts:
                continue
            brier = sum((p - w) ** 2 for p, w in pts) / len(pts)
            L += [f"**{h // 24} day(s) before:** {len(pts)} market prices, Brier {brier:.3f}.", "",
                  "| price bucket | markets | avg price | happened |", "|---|---|---|---|"]
            for k, n, p, r in calibration(pts):
                L.append(f"| {k*10}-{k*10+10}¢ | {n} | {p:.2f} | {r:.2f} |")
            f = fav[h]
            if f[2]:
                L += ["", f"Buying the 60-95¢ favourite every time: {f[2]} bets, return {f[0]/f[1]:+.1%}.", ""]
    L += ["Verdict: too few independent releases per year to prove an edge with a formula. "
          "Treat as watch-only unless calibration shows a large, consistent gap."]
    os.makedirs("state", exist_ok=True)
    open("state/research_econ.md", "w").write("\n".join(L) + "\n")
    print("\n".join(L)[:5000])


if __name__ == "__main__":
    main()
