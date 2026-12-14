# KXAAAGASD: national average above $X

263 days of official prices from Kalshi settlements; wholesale series DGASNYH (NOT available, momentum only).
Next-day forecast error: model 1.19¢ vs 'no change' 1.93¢ over 215 days.
One trade per day (the biggest edge). Each month traded with settings chosen on earlier months.

**Verdict: FAIL.** Out-of-sample: 89 trades, return -1.4% after fees, t = -0.1, 2 of 5 months profitable. (Goal: >= 300 trades, >= +3%, >= 67% of months.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-08 | 12h before close, error spread x0.75, formula weight 0.5, min edge 0.02, buys no | 22 | +0.28 |
| 2026-09 | 12h before close, error spread x1.0, formula weight 0.5, min edge 0.02, buys no | 22 | +0.26 |
| 2026-10 | 12h before close, error spread x1.0, formula weight 0.5, min edge 0.02, buys no | 21 | -0.52 |
| 2026-11 | 12h before close, error spread x1.0, formula weight 0.5, min edge 0.02, buys no | 15 | -0.03 |
| 2026-12 | 12h before close, error spread x1.0, formula weight 0.5, min edge 0.02, buys no | 9 | -0.21 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 12h before close, error spread x0.75, formula weight 0.5, min edge 0.02, buys no | 118 | +25.9% | 1.5 |
| 12h before close, error spread x1.0, formula weight 0.5, min edge 0.02, buys no | 142 | +24.3% | 1.4 |
| 12h before close, error spread x1.0, formula weight 0.5, min edge 0.04, buys no | 121 | +25.7% | 1.3 |
| 12h before close, error spread x0.75, formula weight 0.5, min edge 0.07, buys no | 79 | +23.1% | 1.1 |
| 12h before close, error spread x1.5, formula weight 0.5, min edge 0.02, buys no | 169 | +20.8% | 1.1 |
| 12h before close, error spread x0.75, formula weight 0.5, min edge 0.04, buys no | 101 | +16.6% | 0.9 |
| 12h before close, error spread x1.0, formula weight 0.75, min edge 0.04, buys no | 134 | +12.4% | 0.8 |
| 12h before close, error spread x1.0, formula weight 0.75, min edge 0.07, buys no | 114 | +13.6% | 0.8 |

# KXDIESELD: national average above $X

133 days of official prices from Kalshi settlements; wholesale series DDFUELNYH (NOT available, momentum only).
Next-day forecast error: model 1.13¢ vs 'no change' 2.04¢ over 85 days.
One trade per day (the biggest edge). Each month traded with settings chosen on earlier months.

**Verdict: FAIL.** Out-of-sample: 3 trades, return -100.0% after fees, t = -6.4, 0 of 1 months profitable. (Goal: >= 300 trades, >= +3%, >= 67% of months.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-12 | 6h before close, error spread x1.0, formula weight 1.0, min edge 0.02, buys yes | 3 | -0.38 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 6h before close, error spread x1.0, formula weight 0.75, min edge 0.04, buys yes | 51 | +12.9% | 0.7 |
| 6h before close, error spread x1.0, formula weight 1.0, min edge 0.02, buys yes | 51 | +8.6% | 0.6 |
| 6h before close, error spread x1.0, formula weight 0.75, min edge 0.02, buys yes | 54 | +6.6% | 0.4 |
| 6h before close, error spread x1.0, formula weight 0.75, min edge 0.1, buys both | 54 | +7.2% | 0.3 |
| 6h before close, error spread x1.5, formula weight 1.0, min edge 0.04, buys yes | 50 | +5.2% | 0.3 |
| 6h before close, error spread x1.0, formula weight 0.75, min edge 0.07, buys both | 59 | +5.0% | 0.3 |
| 6h before close, error spread x1.5, formula weight 1.0, min edge 0.02, buys yes | 52 | +4.4% | 0.3 |
| 9h before close, error spread x0.75, formula weight 1.0, min edge 0.04, buys yes | 51 | +2.6% | 0.2 |
