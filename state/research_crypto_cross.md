# Cross-market check: summary

| coin | verdict |
|---|---|
| BTC | FAIL |
| ETH | FAIL |

# BTC: hourly ladder vs 15-minute market

1291 15-minute markets matched to an hourly ladder ending at the same moment.

Accuracy (Brier, lower is better): ladder-implied price vs the 15-minute market's own price

| minutes left | checks | ladder | 15-min market | average of both | typical gap (cents) |
|---|---|---|---|---|---|
| 13 | 1188 | 0.2286 | 0.2289 | 0.2286 | 1.4 |
| 10 | 1096 | 0.1975 | 0.1975 | 0.1973 | 1.6 |
| 8 | 925 | 0.1777 | 0.1781 | 0.1777 | 1.6 |
| 6 | 671 | 0.1858 | 0.1852 | 0.1854 | 1.5 |
| 4 | 343 | 0.1650 | 0.1643 | 0.1645 | 1.6 |
| 3 | 194 | 0.1533 | 0.1547 | 0.1538 | 1.8 |
| 2 | 58 | 0.1679 | 0.1714 | 0.1693 | 2.2 |

**Verdict: FAIL.** Out-of-sample: 91 trades, return +2.6% after fees, t = 0.4, 4 of 5 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks, t >= 2.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | 8 min left, ladder weight 1.0, min edge 0.01, buys both | 30 | -5.08 |
| 2026-W46 | nothing profitable yet | 0 | +0.00 |
| 2026-W47 | 13 min left, ladder weight 0.75, min edge 0.01, buys both | 9 | +1.45 |
| 2026-W48 | 13 min left, ladder weight 0.75, min edge 0.01, buys both | 3 | +0.97 |
| 2026-W49 | 8 min left, ladder weight 1.0, min edge 0.01, buys no | 18 | +3.18 |
| 2026-W50 | 8 min left, ladder weight 1.0, min edge 0.01, buys no | 31 | +0.93 |
| 2026-W51 | 13 min left, ladder weight 1.0, min edge 0.03, buys both | 0 | +0.00 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 8 min left, ladder weight 1.0, min edge 0.01, buys no | 107 | +13.0% | 2.5 |
| 8 min left, ladder weight 1.0, min edge 0.02, buys no | 52 | +14.9% | 2.2 |
| 8 min left, ladder weight 0.75, min edge 0.01, buys no | 56 | +11.0% | 1.6 |
| 13 min left, ladder weight 1.0, min edge 0.02, buys both | 98 | +11.9% | 1.3 |
| 13 min left, ladder weight 1.0, min edge 0.01, buys no | 63 | +13.7% | 1.2 |
| 13 min left, ladder weight 0.75, min edge 0.01, buys both | 98 | +10.5% | 1.2 |
| 10 min left, ladder weight 1.0, min edge 0.01, buys no | 106 | +7.1% | 1.0 |
| 8 min left, ladder weight 0.5, min edge 0.01, buys both | 53 | +6.3% | 0.8 |


# ETH: hourly ladder vs 15-minute market

1291 15-minute markets matched to an hourly ladder ending at the same moment.

Accuracy (Brier, lower is better): ladder-implied price vs the 15-minute market's own price

| minutes left | checks | ladder | 15-min market | average of both | typical gap (cents) |
|---|---|---|---|---|---|
| 13 | 991 | 0.2284 | 0.2246 | 0.2255 | 1.6 |
| 10 | 811 | 0.2052 | 0.1880 | 0.1942 | 2.0 |
| 8 | 608 | 0.1802 | 0.1615 | 0.1665 | 2.2 |
| 6 | 351 | 0.2007 | 0.1644 | 0.1747 | 2.9 |
| 4 | 168 | 0.1902 | 0.1336 | 0.1467 | 4.8 |

**Verdict: FAIL.** Out-of-sample: 99 trades, return -5.6% after fees, t = -0.5, 2 of 6 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks, t >= 2.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | 13 min left, ladder weight 1.0, min edge 0.01, buys both | 12 | +0.10 |
| 2026-W46 | 13 min left, ladder weight 1.0, min edge 0.02, buys both | 33 | -3.32 |
| 2026-W47 | 13 min left, ladder weight 1.0, min edge 0.01, buys yes | 4 | -0.67 |
| 2026-W48 | 8 min left, ladder weight 1.0, min edge 0.01, buys no | 3 | -0.23 |
| 2026-W49 | 8 min left, ladder weight 1.0, min edge 0.01, buys no | 27 | +2.68 |
| 2026-W50 | 8 min left, ladder weight 1.0, min edge 0.01, buys no | 20 | -0.82 |
| 2026-W51 | 8 min left, ladder weight 1.0, min edge 0.01, buys no | 0 | +0.00 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 8 min left, ladder weight 1.0, min edge 0.01, buys no | 100 | +17.0% | 1.7 |
| 8 min left, ladder weight 1.0, min edge 0.03, buys no | 54 | +25.9% | 1.5 |
| 8 min left, ladder weight 1.0, min edge 0.02, buys no | 69 | +19.1% | 1.4 |
| 8 min left, ladder weight 0.75, min edge 0.01, buys no | 79 | +15.2% | 1.2 |
| 13 min left, ladder weight 1.0, min edge 0.03, buys yes | 68 | +16.8% | 1.1 |
| 13 min left, ladder weight 0.75, min edge 0.02, buys yes | 68 | +16.6% | 1.1 |
| 8 min left, ladder weight 0.75, min edge 0.02, buys no | 59 | +17.9% | 1.1 |
| 8 min left, ladder weight 1.0, min edge 0.01, buys both | 215 | +4.3% | 0.6 |
