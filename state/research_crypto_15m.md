# 15-minute crypto: summary

| market | formula | formula with handicap | market-only |
|---|---|---|---|
| KXBTC15M | FAIL | FAIL | FAIL |
| KXETH15M | FAIL | PASS | FAIL |
| KXSOL15M | FAIL | FAIL | FAIL |

# KXBTC15M: 15-minute up/down

5296 settled markets, 2026-W43 to 2026-W51; BTC-USD 1-minute prices from Coinbase.

Accuracy (Brier score, lower is better): formula vs Kalshi's own price

| minutes left | checks | formula | Kalshi |
|---|---|---|---|
| 13 | 5296 | 0.2237 | 0.2226 |
| 10 | 5296 | 0.1950 | 0.1940 |
| 7 | 5296 | 0.1560 | 0.1541 |
| 5 | 5296 | 0.1314 | 0.1293 |
| 3 | 5296 | 0.0941 | 0.0912 |
| 2 | 5296 | 0.0721 | 0.0676 |

Is Kalshi's price honest? (5 minutes left: price bucket, markets, avg price, how often YES won)

| bucket | n | avg price | YES won |
|---|---|---|---|
| 0.0-0.1 | 1105 | 0.041 | 0.038 |
| 0.1-0.2 | 549 | 0.146 | 0.186 |
| 0.2-0.3 | 437 | 0.248 | 0.211 |
| 0.3-0.4 | 354 | 0.350 | 0.345 |
| 0.4-0.5 | 338 | 0.449 | 0.482 |
| 0.5-0.6 | 308 | 0.551 | 0.532 |
| 0.6-0.7 | 334 | 0.649 | 0.590 |
| 0.7-0.8 | 371 | 0.752 | 0.741 |
| 0.8-0.9 | 480 | 0.855 | 0.831 |
| 0.9-1.0 | 1020 | 0.961 | 0.968 |

## KXBTC15M: Formula, same-minute prices


**Verdict: FAIL.** Out-of-sample: 289 trades, return -6.3% after fees, t = -1.5, 1 of 6 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | 3 min left, vol from last 30 min x1.0, formula weight 0.75, min edge 0.02, buys yes | 103 | -5.66 |
| 2026-W46 | 10 min left, vol from last 30 min x1.25, formula weight 1.0, min edge 0.08, buys both | 64 | -0.04 |
| 2026-W47 | 7 min left, vol from last 120 min x0.8, formula weight 0.5, min edge 0.02, buys no | 46 | +2.62 |
| 2026-W48 | 7 min left, vol from last 120 min x0.8, formula weight 0.5, min edge 0.02, buys no | 64 | -4.32 |
| 2026-W49 | 13 min left, vol from last 720 min x1.0, formula weight 0.5, min edge 0.05, buys no | 6 | -0.99 |
| 2026-W50 | 3 min left, vol from last 120 min x0.8, formula weight 0.75, min edge 0.08, buys yes | 6 | -0.69 |
| 2026-W51 | 3 min left, vol from last 120 min x1.25, formula weight 0.5, min edge 0.08, buys yes | 0 | +0.00 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 10 min left, vol from last 120 min x1.0, formula weight 0.5, min edge 0.02, buys no | 274 | +7.8% | 2.2 |
| 10 min left, vol from last 120 min x1.0, formula weight 1.0, min edge 0.02, buys no | 930 | +5.3% | 2.1 |
| 3 min left, vol from last 120 min x1.25, formula weight 0.5, min edge 0.08, buys yes | 73 | +57.7% | 2.0 |
| 3 min left, vol from last 120 min x0.8, formula weight 0.75, min edge 0.08, buys yes | 64 | +26.0% | 2.0 |
| 13 min left, vol from last 120 min x0.8, formula weight 0.5, min edge 0.05, buys no | 78 | +10.9% | 2.0 |
| 13 min left, vol from last 120 min x0.8, formula weight 0.75, min edge 0.08, buys no | 93 | +10.0% | 1.9 |
| 7 min left, vol from last 30 min x1.25, formula weight 0.5, min edge 0.05, buys yes | 126 | +41.6% | 1.9 |
| 10 min left, vol from last 30 min x0.8, formula weight 1.0, min edge 0.08, buys no | 311 | +5.5% | 1.9 |


## KXBTC15M: Formula, Coinbase price 1 minute old (handicap)


**Verdict: FAIL.** Out-of-sample: 475 trades, return +0.7% after fees, t = 0.2, 2 of 7 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | 10 min left, vol from last 720 min x1.25, formula weight 0.75, min edge 0.08, buys no | 85 | -2.81 |
| 2026-W46 | 10 min left, vol from last 30 min x0.8, formula weight 0.75, min edge 0.05, buys no | 127 | +4.95 |
| 2026-W47 | 10 min left, vol from last 120 min x0.8, formula weight 0.5, min edge 0.05, buys no | 70 | -0.19 |
| 2026-W48 | 10 min left, vol from last 120 min x0.8, formula weight 0.5, min edge 0.05, buys no | 47 | -2.11 |
| 2026-W49 | 10 min left, vol from last 30 min x0.8, formula weight 0.5, min edge 0.05, buys no | 70 | +4.70 |
| 2026-W50 | 10 min left, vol from last 30 min x0.8, formula weight 0.5, min edge 0.05, buys no | 65 | -2.70 |
| 2026-W51 | 10 min left, vol from last 120 min x0.8, formula weight 0.5, min edge 0.05, buys no | 11 | -0.24 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 10 min left, vol from last 120 min x0.8, formula weight 0.5, min edge 0.05, buys no | 510 | +7.1% | 1.7 |
| 10 min left, vol from last 30 min x0.8, formula weight 0.75, min edge 0.08, buys no | 602 | +6.2% | 1.7 |
| 10 min left, vol from last 30 min x0.8, formula weight 0.5, min edge 0.05, buys no | 551 | +6.3% | 1.6 |
| 10 min left, vol from last 30 min x0.8, formula weight 0.75, min edge 0.02, buys no | 1638 | +3.1% | 1.5 |
| 10 min left, vol from last 120 min x0.8, formula weight 0.5, min edge 0.03, buys no | 876 | +4.6% | 1.5 |
| 10 min left, vol from last 720 min x1.25, formula weight 0.75, min edge 0.08, buys no | 687 | +8.5% | 1.5 |
| 7 min left, vol from last 120 min x0.8, formula weight 0.5, min edge 0.05, buys no | 527 | +7.1% | 1.4 |
| 10 min left, vol from last 120 min x0.8, formula weight 0.75, min edge 0.05, buys no | 949 | +4.2% | 1.4 |


## KXBTC15M: market-only (buy a side in a price band)


**Verdict: FAIL.** Out-of-sample: 1249 trades, return -2.3% after fees, t = -0.4, 3 of 7 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | 10 min left, buy the side priced 0.15-0.30 | 230 | -3.29 |
| 2026-W46 | 10 min left, buy the side priced 0.15-0.30 | 243 | -4.58 |
| 2026-W47 | 5 min left, buy the side priced 0.05-0.15 | 165 | -3.88 |
| 2026-W48 | 10 min left, buy the side priced 0.15-0.30 | 219 | +4.39 |
| 2026-W49 | 10 min left, buy the side priced 0.15-0.30 | 224 | -2.81 |
| 2026-W50 | 5 min left, buy the side priced 0.05-0.15 | 153 | +2.92 |
| 2026-W51 | 5 min left, buy the side priced 0.05-0.15 | 15 | +1.41 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 5 min left, buy the side priced 0.05-0.15 | 1220 | +10.8% | 1.2 |
| 10 min left, buy the side priced 0.15-0.30 | 1701 | -0.2% | -0.0 |
| 10 min left, buy the side priced 0.85-0.95 | 848 | -0.1% | -0.1 |
| 13 min left, buy the side priced 0.05-0.15 | 103 | -1.5% | -0.1 |
| 3 min left, buy the side priced 0.15-0.30 | 865 | -1.5% | -0.2 |
| 5 min left, buy the side priced 0.30-0.45 | 1062 | -1.0% | -0.3 |
| 2 min left, buy the side priced 0.15-0.30 | 628 | -2.0% | -0.3 |
| 7 min left, buy the side priced 0.85-0.95 | 1395 | -0.6% | -0.7 |


# KXETH15M: 15-minute up/down

5297 settled markets, 2026-W43 to 2026-W51; ETH-USD 1-minute prices from Coinbase.

Accuracy (Brier score, lower is better): formula vs Kalshi's own price

| minutes left | checks | formula | Kalshi |
|---|---|---|---|
| 13 | 5297 | 0.2208 | 0.2191 |
| 10 | 5297 | 0.1919 | 0.1892 |
| 7 | 5297 | 0.1535 | 0.1504 |
| 5 | 5297 | 0.1243 | 0.1211 |
| 3 | 5297 | 0.0861 | 0.0826 |
| 2 | 5297 | 0.0659 | 0.0623 |

Is Kalshi's price honest? (5 minutes left: price bucket, markets, avg price, how often YES won)

| bucket | n | avg price | YES won |
|---|---|---|---|
| 0.0-0.1 | 1135 | 0.038 | 0.033 |
| 0.1-0.2 | 575 | 0.148 | 0.158 |
| 0.2-0.3 | 415 | 0.250 | 0.236 |
| 0.3-0.4 | 323 | 0.349 | 0.384 |
| 0.4-0.5 | 302 | 0.449 | 0.391 |
| 0.5-0.6 | 284 | 0.547 | 0.535 |
| 0.6-0.7 | 304 | 0.652 | 0.632 |
| 0.7-0.8 | 385 | 0.750 | 0.735 |
| 0.8-0.9 | 471 | 0.854 | 0.828 |
| 0.9-1.0 | 1103 | 0.963 | 0.977 |

## KXETH15M: Formula, same-minute prices


**Verdict: FAIL.** Out-of-sample: 178 trades, return -6.1% after fees, t = -0.7, 2 of 7 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | 13 min left, vol from last 720 min x0.8, formula weight 0.75, min edge 0.05, buys yes | 39 | -5.45 |
| 2026-W46 | 13 min left, vol from last 720 min x1.25, formula weight 0.75, min edge 0.08, buys yes | 28 | +3.89 |
| 2026-W47 | 13 min left, vol from last 720 min x1.25, formula weight 0.75, min edge 0.08, buys yes | 32 | -0.27 |
| 2026-W48 | 13 min left, vol from last 720 min x1.25, formula weight 0.75, min edge 0.08, buys yes | 22 | -1.31 |
| 2026-W49 | 3 min left, vol from last 120 min x0.8, formula weight 0.75, min edge 0.05, buys yes | 27 | -0.04 |
| 2026-W50 | 3 min left, vol from last 30 min x0.8, formula weight 0.5, min edge 0.03, buys yes | 28 | -0.84 |
| 2026-W51 | 2 min left, vol from last 30 min x0.8, formula weight 0.5, min edge 0.05, buys both | 2 | +0.06 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 2 min left, vol from last 30 min x0.8, formula weight 0.5, min edge 0.05, buys both | 163 | +21.4% | 2.0 |
| 3 min left, vol from last 30 min x0.8, formula weight 0.5, min edge 0.03, buys yes | 194 | +12.6% | 1.9 |
| 2 min left, vol from last 30 min x0.8, formula weight 0.5, min edge 0.03, buys yes | 252 | +14.4% | 1.9 |
| 2 min left, vol from last 30 min x0.8, formula weight 0.5, min edge 0.05, buys yes | 102 | +25.3% | 1.9 |
| 2 min left, vol from last 120 min x0.8, formula weight 0.75, min edge 0.08, buys yes | 131 | +25.2% | 1.9 |
| 2 min left, vol from last 30 min x1.25, formula weight 0.5, min edge 0.05, buys yes | 335 | +22.9% | 1.8 |
| 2 min left, vol from last 30 min x1.0, formula weight 0.5, min edge 0.03, buys yes | 359 | +17.5% | 1.8 |
| 2 min left, vol from last 30 min x0.8, formula weight 0.75, min edge 0.08, buys yes | 114 | +21.2% | 1.7 |


## KXETH15M: Formula, Coinbase price 1 minute old (handicap)


**Verdict: PASS.** Out-of-sample: 342 trades, return +3.1% after fees, t = 0.5, 5 of 7 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | 10 min left, vol from last 120 min x1.0, formula weight 0.5, min edge 0.05, buys no | 70 | +7.64 |
| 2026-W46 | 10 min left, vol from last 120 min x1.0, formula weight 0.5, min edge 0.05, buys no | 67 | +0.82 |
| 2026-W47 | 10 min left, vol from last 720 min x0.8, formula weight 0.75, min edge 0.08, buys no | 84 | +0.12 |
| 2026-W48 | 10 min left, vol from last 720 min x0.8, formula weight 0.75, min edge 0.08, buys no | 74 | -5.46 |
| 2026-W49 | 10 min left, vol from last 720 min x0.8, formula weight 0.5, min edge 0.08, buys no | 27 | +1.39 |
| 2026-W50 | 10 min left, vol from last 720 min x0.8, formula weight 0.5, min edge 0.08, buys no | 17 | +0.02 |
| 2026-W51 | 10 min left, vol from last 720 min x0.8, formula weight 0.5, min edge 0.08, buys no | 3 | -0.71 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 10 min left, vol from last 720 min x1.0, formula weight 0.5, min edge 0.08, buys no | 225 | +17.6% | 1.7 |
| 10 min left, vol from last 720 min x0.8, formula weight 0.5, min edge 0.08, buys no | 216 | +13.7% | 1.7 |
| 10 min left, vol from last 720 min x1.25, formula weight 0.5, min edge 0.08, buys no | 308 | +17.6% | 1.6 |
| 10 min left, vol from last 720 min x0.8, formula weight 0.75, min edge 0.08, buys no | 621 | +6.2% | 1.4 |
| 10 min left, vol from last 120 min x1.0, formula weight 0.5, min edge 0.08, buys no | 161 | +14.2% | 1.3 |
| 10 min left, vol from last 30 min x0.8, formula weight 0.5, min edge 0.08, buys no | 198 | +10.2% | 1.3 |
| 10 min left, vol from last 720 min x0.8, formula weight 0.5, min edge 0.05, buys no | 572 | +6.0% | 1.2 |
| 10 min left, vol from last 120 min x1.0, formula weight 0.5, min edge 0.05, buys no | 517 | +7.2% | 1.2 |


## KXETH15M: market-only (buy a side in a price band)


**Verdict: FAIL.** Out-of-sample: 544 trades, return -6.0% after fees, t = -0.8, 1 of 7 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | 10 min left, buy the side priced 0.15-0.30 | 233 | -1.64 |
| 2026-W46 | 2 min left, buy the side priced 0.30-0.45 | 57 | -2.00 |
| 2026-W47 | 13 min left, buy the side priced 0.05-0.15 | 20 | -0.37 |
| 2026-W48 | 10 min left, buy the side priced 0.15-0.30 | 211 | -4.29 |
| 2026-W49 | 13 min left, buy the side priced 0.05-0.15 | 11 | +1.88 |
| 2026-W50 | 13 min left, buy the side priced 0.05-0.15 | 11 | -1.28 |
| 2026-W51 | 13 min left, buy the side priced 0.05-0.15 | 1 | -0.14 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 13 min left, buy the side priced 0.05-0.15 | 136 | +23.3% | 0.9 |
| 3 min left, buy the side priced 0.85-0.95 | 1060 | +0.3% | 0.4 |
| 5 min left, buy the side priced 0.30-0.45 | 961 | +0.5% | 0.1 |
| 5 min left, buy the side priced 0.85-0.95 | 1360 | -0.2% | -0.2 |
| 2 min left, buy the side priced 0.05-0.15 | 734 | -4.2% | -0.4 |
| 10 min left, buy the side priced 0.15-0.30 | 1731 | -1.7% | -0.4 |
| 2 min left, buy the side priced 0.55-0.70 | 420 | -2.0% | -0.5 |
| 2 min left, buy the side priced 0.15-0.30 | 620 | -5.8% | -0.8 |


# KXSOL15M: 15-minute up/down

5298 settled markets, 2026-W43 to 2026-W51; SOL-USD 1-minute prices from Coinbase.

Accuracy (Brier score, lower is better): formula vs Kalshi's own price

| minutes left | checks | formula | Kalshi |
|---|---|---|---|
| 13 | 5298 | 0.2219 | 0.2209 |
| 10 | 5298 | 0.1912 | 0.1903 |
| 7 | 5298 | 0.1534 | 0.1520 |
| 5 | 5298 | 0.1245 | 0.1228 |
| 3 | 5298 | 0.0892 | 0.0868 |
| 2 | 5298 | 0.0682 | 0.0660 |

Is Kalshi's price honest? (5 minutes left: price bucket, markets, avg price, how often YES won)

| bucket | n | avg price | YES won |
|---|---|---|---|
| 0.0-0.1 | 1174 | 0.039 | 0.045 |
| 0.1-0.2 | 521 | 0.146 | 0.152 |
| 0.2-0.3 | 448 | 0.247 | 0.241 |
| 0.3-0.4 | 301 | 0.347 | 0.312 |
| 0.4-0.5 | 292 | 0.451 | 0.442 |
| 0.5-0.6 | 292 | 0.551 | 0.545 |
| 0.6-0.7 | 329 | 0.648 | 0.620 |
| 0.7-0.8 | 369 | 0.752 | 0.734 |
| 0.8-0.9 | 463 | 0.853 | 0.834 |
| 0.9-1.0 | 1109 | 0.964 | 0.971 |

## KXSOL15M: Formula, same-minute prices


**Verdict: FAIL.** Out-of-sample: 83 trades, return -9.2% after fees, t = -1.1, 1 of 7 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | 13 min left, vol from last 720 min x0.8, formula weight 0.5, min edge 0.03, buys yes | 24 | -3.08 |
| 2026-W46 | 13 min left, vol from last 720 min x1.0, formula weight 0.75, min edge 0.08, buys both | 14 | -0.15 |
| 2026-W47 | 10 min left, vol from last 120 min x1.0, formula weight 0.75, min edge 0.05, buys yes | 12 | -0.51 |
| 2026-W48 | 5 min left, vol from last 120 min x1.25, formula weight 0.5, min edge 0.08, buys both | 7 | -0.91 |
| 2026-W49 | 10 min left, vol from last 30 min x1.0, formula weight 0.75, min edge 0.05, buys no | 9 | -1.64 |
| 2026-W50 | 10 min left, vol from last 120 min x1.0, formula weight 0.5, min edge 0.02, buys no | 15 | +2.42 |
| 2026-W51 | 10 min left, vol from last 120 min x1.0, formula weight 0.5, min edge 0.02, buys no | 2 | -0.01 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 10 min left, vol from last 120 min x1.0, formula weight 0.5, min edge 0.02, buys no | 259 | +15.1% | 2.5 |
| 10 min left, vol from last 120 min x1.0, formula weight 1.0, min edge 0.05, buys no | 318 | +12.8% | 2.2 |
| 10 min left, vol from last 120 min x1.0, formula weight 0.75, min edge 0.03, buys no | 376 | +10.0% | 1.9 |
| 10 min left, vol from last 120 min x1.0, formula weight 0.75, min edge 0.02, buys no | 581 | +7.7% | 1.8 |
| 10 min left, vol from last 120 min x1.25, formula weight 1.0, min edge 0.08, buys no | 313 | +19.6% | 1.7 |
| 3 min left, vol from last 30 min x1.25, formula weight 1.0, min edge 0.08, buys yes | 517 | +15.9% | 1.6 |
| 2 min left, vol from last 30 min x1.25, formula weight 0.5, min edge 0.02, buys yes | 610 | +13.4% | 1.6 |
| 10 min left, vol from last 30 min x1.0, formula weight 1.0, min edge 0.08, buys no | 63 | +24.1% | 1.6 |


## KXSOL15M: Formula, Coinbase price 1 minute old (handicap)


**Verdict: FAIL.** Out-of-sample: 397 trades, return -3.4% after fees, t = -0.6, 1 of 7 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | 10 min left, vol from last 30 min x0.8, formula weight 0.5, min edge 0.05, buys no | 57 | -1.04 |
| 2026-W46 | 10 min left, vol from last 30 min x0.8, formula weight 0.5, min edge 0.05, buys no | 58 | +9.34 |
| 2026-W47 | 10 min left, vol from last 30 min x0.8, formula weight 0.75, min edge 0.08, buys no | 65 | -0.09 |
| 2026-W48 | 10 min left, vol from last 30 min x0.8, formula weight 0.5, min edge 0.05, buys no | 58 | -5.80 |
| 2026-W49 | 10 min left, vol from last 30 min x0.8, formula weight 0.5, min edge 0.05, buys no | 67 | -4.30 |
| 2026-W50 | 10 min left, vol from last 720 min x1.0, formula weight 1.0, min edge 0.08, buys no | 80 | -2.89 |
| 2026-W51 | 2 min left, vol from last 120 min x1.25, formula weight 0.5, min edge 0.05, buys no | 12 | -0.96 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 2 min left, vol from last 120 min x1.25, formula weight 0.5, min edge 0.05, buys no | 525 | +12.8% | 1.6 |
| 7 min left, vol from last 120 min x0.8, formula weight 1.0, min edge 0.08, buys no | 787 | +5.9% | 1.6 |
| 2 min left, vol from last 120 min x1.25, formula weight 0.75, min edge 0.08, buys no | 508 | +12.2% | 1.5 |
| 10 min left, vol from last 720 min x1.0, formula weight 1.0, min edge 0.08, buys no | 956 | +5.2% | 1.2 |
| 10 min left, vol from last 120 min x1.0, formula weight 0.5, min edge 0.05, buys no | 502 | +7.4% | 1.2 |
| 10 min left, vol from last 120 min x0.8, formula weight 0.5, min edge 0.05, buys no | 448 | +6.0% | 1.2 |
| 7 min left, vol from last 720 min x0.8, formula weight 1.0, min edge 0.08, buys no | 872 | +4.3% | 1.1 |
| 10 min left, vol from last 720 min x1.0, formula weight 0.5, min edge 0.03, buys no | 980 | +4.7% | 1.1 |


## KXSOL15M: market-only (buy a side in a price band)


**Verdict: FAIL.** Out-of-sample: 424 trades, return -3.6% after fees, t = -0.6, 2 of 7 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | 2 min left, buy the side priced 0.30-0.45 | 68 | -1.54 |
| 2026-W46 | 2 min left, buy the side priced 0.30-0.45 | 66 | -1.47 |
| 2026-W47 | 3 min left, buy the side priced 0.15-0.30 | 101 | -2.83 |
| 2026-W48 | 2 min left, buy the side priced 0.30-0.45 | 50 | -4.65 |
| 2026-W49 | 2 min left, buy the side priced 0.30-0.45 | 55 | +6.20 |
| 2026-W50 | 2 min left, buy the side priced 0.30-0.45 | 76 | -1.94 |
| 2026-W51 | 2 min left, buy the side priced 0.30-0.45 | 8 | +0.86 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 2 min left, buy the side priced 0.30-0.45 | 474 | +5.7% | 1.0 |
| 3 min left, buy the side priced 0.15-0.30 | 835 | +5.7% | 0.9 |
| 5 min left, buy the side priced 0.05-0.15 | 1211 | +3.9% | 0.4 |
| 7 min left, buy the side priced 0.05-0.15 | 1182 | +3.5% | 0.4 |
| 10 min left, buy the side priced 0.15-0.30 | 1741 | +1.4% | 0.3 |
| 2 min left, buy the side priced 0.05-0.15 | 760 | +2.6% | 0.2 |
| 3 min left, buy the side priced 0.30-0.45 | 644 | +0.8% | 0.2 |
| 13 min left, buy the side priced 0.05-0.15 | 124 | -0.0% | -0.0 |
