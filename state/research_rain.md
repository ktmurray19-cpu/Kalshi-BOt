# KXRAIN: will it rain in <city> today

3964 city-days across 39 cities; forecasts issued ~48h ahead (no look-ahead).
Accuracy 24h before close (Brier, lower is better): model 0.084 vs market 0.058 over 3029 city-days.
Each market is its own trade. Each month traded with settings chosen on earlier months.

**Verdict: FAIL.** Out-of-sample: 83 trades, return -6.8% after fees, t = -0.8, 1 of 3 months profitable. (Goal: >= 300 trades, >= +3%, >= 67% of months.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-10 | 12h before close, formula weight 1.0, min edge 0.06, buys no | 44 | -3.41 |
| 2026-11 | 6h before close, formula weight 0.5, min edge 0.03, buys no | 31 | +0.78 |
| 2026-12 | 18h before close, formula weight 0.5, min edge 0.15, buys no | 8 | -0.09 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 18h before close, formula weight 0.5, min edge 0.15, buys no | 63 | +34.4% | 1.9 |
| 12h before close, formula weight 1.0, min edge 0.03, buys no | 213 | +7.0% | 1.7 |
| 6h before close, formula weight 0.5, min edge 0.03, buys no | 84 | +11.7% | 1.4 |
| 18h before close, formula weight 0.5, min edge 0.1, buys no | 136 | +14.2% | 1.3 |
| 12h before close, formula weight 0.75, min edge 0.03, buys no | 214 | +6.2% | 1.2 |
| 12h before close, formula weight 0.5, min edge 0.03, buys no | 204 | +7.8% | 1.2 |
| 12h before close, formula weight 0.75, min edge 0.06, buys no | 157 | +7.7% | 1.2 |
| 6h before close, formula weight 1.0, min edge 0.03, buys no | 75 | +6.0% | 1.1 |
