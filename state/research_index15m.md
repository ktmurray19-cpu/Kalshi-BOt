# 15-minute crypto: summary

| market | formula | formula with handicap | market-only |
|---|---|---|---|
| KXINX15M | FAIL | FAIL | FAIL |

# KXINX15M: 15-minute up/down

649 settled markets, 2026-W47 to 2026-W51; ^GSPC 1-minute prices from Coinbase.

Accuracy (Brier score, lower is better): formula vs Kalshi's own price

| minutes left | checks | formula | Kalshi |
|---|---|---|---|
| 13 | 368 | 0.2165 | 0.2161 |
| 10 | 368 | 0.1974 | 0.1987 |
| 7 | 388 | 0.1573 | 0.1543 |
| 5 | 388 | 0.1350 | 0.1328 |
| 3 | 388 | 0.0986 | 0.0983 |
| 2 | 388 | 0.0799 | 0.0799 |

Is Kalshi's price honest? (5 minutes left: price bucket, markets, avg price, how often YES won)

| bucket | n | avg price | YES won |
|---|---|---|---|
| 0.0-0.1 | 71 | 0.051 | 0.042 |
| 0.1-0.2 | 42 | 0.149 | 0.048 |
| 0.2-0.3 | 27 | 0.249 | 0.185 |
| 0.3-0.4 | 36 | 0.340 | 0.361 |
| 0.4-0.5 | 19 | 0.458 | 0.368 |
| 0.5-0.6 | 29 | 0.542 | 0.310 |
| 0.6-0.7 | 21 | 0.648 | 0.619 |
| 0.7-0.8 | 32 | 0.747 | 0.531 |
| 0.8-0.9 | 23 | 0.849 | 0.826 |
| 0.9-1.0 | 88 | 0.954 | 0.943 |

## KXINX15M: Formula, same-minute prices


**Verdict: FAIL.** Out-of-sample: 23 trades, return +10.8% after fees, t = 1.2, 1 of 2 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks, t >= 2.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W49 | 7 min left, vol from last 30 min x0.8, formula weight 0.75, min edge 0.02, buys no | 16 | +2.06 |
| 2026-W50 | 10 min left, vol from last 30 min x1.25, formula weight 0.5, min edge 0.02, buys no | 7 | -0.41 |
| 2026-W51 | 2 min left, vol from last 30 min x0.8, formula weight 0.75, min edge 0.05, buys both | 0 | +0.00 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 7 min left, vol from last 30 min x0.8, formula weight 1.0, min edge 0.05, buys no | 53 | +16.6% | 3.5 |
| 7 min left, vol from last 30 min x0.8, formula weight 0.75, min edge 0.02, buys no | 98 | +12.5% | 3.4 |
| 7 min left, vol from last 30 min x0.8, formula weight 0.75, min edge 0.03, buys no | 66 | +13.8% | 3.4 |
| 2 min left, vol from last 30 min x0.8, formula weight 1.0, min edge 0.05, buys no | 52 | +14.9% | 3.1 |
| 7 min left, vol from last 30 min x0.8, formula weight 1.0, min edge 0.03, buys no | 105 | +11.3% | 3.1 |
| 2 min left, vol from last 30 min x0.8, formula weight 0.75, min edge 0.03, buys no | 58 | +13.3% | 3.0 |
| 10 min left, vol from last 30 min x1.25, formula weight 0.5, min edge 0.02, buys no | 54 | +70.3% | 2.8 |
| 7 min left, vol from last 30 min x0.8, formula weight 1.0, min edge 0.02, buys no | 127 | +9.6% | 2.7 |


## KXINX15M: Formula, Coinbase price 1 minute old (handicap)


**Verdict: FAIL.** Out-of-sample: 54 trades, return +8.3% after fees, t = 0.7, 1 of 3 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks, t >= 2.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W49 | 7 min left, vol from last 30 min x0.8, formula weight 0.5, min edge 0.02, buys no | 34 | +3.71 |
| 2026-W50 | 7 min left, vol from last 120 min x0.8, formula weight 0.5, min edge 0.03, buys no | 19 | -1.46 |
| 2026-W51 | 5 min left, vol from last 30 min x1.0, formula weight 1.0, min edge 0.03, buys no | 1 | -0.09 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 5 min left, vol from last 30 min x1.0, formula weight 1.0, min edge 0.03, buys no | 136 | +27.8% | 3.5 |
| 5 min left, vol from last 30 min x1.0, formula weight 0.75, min edge 0.02, buys no | 138 | +29.0% | 3.4 |
| 5 min left, vol from last 30 min x1.0, formula weight 1.0, min edge 0.02, buys no | 144 | +24.4% | 3.1 |
| 5 min left, vol from last 30 min x1.25, formula weight 0.75, min edge 0.03, buys no | 129 | +35.9% | 3.0 |
| 5 min left, vol from last 30 min x1.25, formula weight 0.75, min edge 0.02, buys no | 147 | +32.7% | 3.0 |
| 5 min left, vol from last 120 min x0.8, formula weight 0.75, min edge 0.02, buys no | 107 | +22.9% | 2.9 |
| 5 min left, vol from last 30 min x1.25, formula weight 1.0, min edge 0.05, buys no | 116 | +35.9% | 2.8 |
| 5 min left, vol from last 30 min x0.8, formula weight 0.5, min edge 0.03, buys no | 87 | +23.2% | 2.8 |


## KXINX15M: market-only (buy a side in a price band)


**Verdict: FAIL.** Out-of-sample: 63 trades, return -31.8% after fees, t = -1.0, 1 of 3 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks, t >= 2.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W49 | 3 min left, buy the side priced 0.05-0.15 | 33 | +0.86 |
| 2026-W50 | 3 min left, buy the side priced 0.05-0.15 | 26 | -2.37 |
| 2026-W51 | 2 min left, buy the side priced 0.05-0.15 | 4 | -0.35 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 2 min left, buy the side priced 0.55-0.70 | 62 | +8.4% | 0.9 |
| 7 min left, buy the side priced 0.85-0.95 | 150 | +2.0% | 0.8 |
| 10 min left, buy the side priced 0.05-0.15 | 80 | +9.5% | 0.3 |
| 13 min left, buy the side priced 0.55-0.70 | 339 | +1.2% | 0.3 |
| 3 min left, buy the side priced 0.55-0.70 | 83 | -0.9% | -0.1 |
| 5 min left, buy the side priced 0.30-0.45 | 134 | -1.7% | -0.2 |
| 2 min left, buy the side priced 0.05-0.15 | 158 | -6.7% | -0.3 |
| 10 min left, buy the side priced 0.15-0.30 | 218 | -4.1% | -0.4 |
