# Afternoon thermometer: daily highs

7212 city-days with hourly prices and airport readings.
At each check time: highest reading so far today -> the official high can't be lower (minus a safety margin) -> chance of each bracket -> compare with the market.
One trade per city-day. Each month traded with settings chosen on earlier months.

**Verdict: FAIL.** Out-of-sample: 122 trades, return -16.7% after fees, t = -0.9, 2 of 11 months profitable. (Goal: >= 300 trades, >= +3%, >= 67% of months.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 26FEB | 4h before close, safety margin 0°F, late-rise spread 1.5, formula weight 0.5, min edge 0.07, buys no | 31 | -1.63 |
| 26MAR | 4h before close, safety margin 0°F, late-rise spread 1.5, formula weight 0.5, min edge 0.07, buys no | 30 | +2.76 |
| 26APR | 4h before close, safety margin 0°F, late-rise spread 1.5, formula weight 0.5, min edge 0.07, buys no | 13 | -0.41 |
| 26MAY | 3h before close, safety margin 0°F, late-rise spread 1.5, formula weight 0.5, min edge 0.07, buys both | 3 | +0.60 |
| 26JUN | 3h before close, safety margin 0°F, late-rise spread 1.5, formula weight 0.5, min edge 0.07, buys both | 6 | -0.74 |
| 26JUL | 4h before close, safety margin 0°F, late-rise spread 1.5, formula weight 0.5, min edge 0.07, buys no | 8 | -0.66 |
| 26AUG | 4h before close, safety margin 0°F, late-rise spread 1.5, formula weight 0.5, min edge 0.07, buys no | 1 | -0.07 |
| 26SEP | 4h before close, safety margin 0°F, late-rise spread 1.5, formula weight 0.5, min edge 0.07, buys no | 10 | -0.93 |
| 26OCT | 4h before close, safety margin 0°F, late-rise spread 1.5, formula weight 0.5, min edge 0.07, buys no | 6 | -0.78 |
| 26NOV | 4h before close, safety margin 0°F, late-rise spread 1.5, formula weight 0.5, min edge 0.07, buys no | 9 | -0.27 |
| 26DEC | 4h before close, safety margin 0°F, late-rise spread 1.5, formula weight 0.5, min edge 0.07, buys no | 5 | -0.89 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 4h before close, safety margin 0°F, late-rise spread 1.5, formula weight 0.5, min edge 0.07, buys no | 174 | +20.0% | 1.3 |
| 3h before close, safety margin 0°F, late-rise spread 1.5, formula weight 0.5, min edge 0.07, buys both | 150 | +17.6% | 1.2 |
| 3h before close, safety margin 0°F, late-rise spread 1.5, formula weight 0.75, min edge 0.07, buys no | 85 | +12.4% | 1.1 |
| 3h before close, safety margin 0°F, late-rise spread 1.5, formula weight 0.75, min edge 0.1, buys no | 74 | +15.5% | 1.1 |
| 3h before close, safety margin 0°F, late-rise spread 1.0, formula weight 0.5, min edge 0.1, buys yes | 83 | +25.5% | 1.1 |
| 3h before close, safety margin 0°F, late-rise spread 1.5, formula weight 0.5, min edge 0.1, buys both | 136 | +17.1% | 1.0 |
| 3h before close, safety margin 0°F, late-rise spread 1.5, formula weight 0.5, min edge 0.04, buys no | 148 | +11.4% | 1.0 |
| 4h before close, safety margin 0°F, late-rise spread 1.0, formula weight 0.5, min edge 0.07, buys no | 129 | +13.9% | 0.9 |
