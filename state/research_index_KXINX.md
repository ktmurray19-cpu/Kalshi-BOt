# Stock index markets: summary

| market | formula | market-only |
|---|---|---|
| KXINX | FAIL | FAIL |

# KXINX: daily close (^GSPC)

388 settled days, 2025-W23 to 2026-W50; ^GSPC and ^VIX hourly bars from Yahoo.

Accuracy on brackets in play (Brier, lower is better): formula vs Kalshi's own price

| hours before close | checks | formula | Kalshi |
|---|---|---|---|
| 1 | 1496 | 0.1680 | 0.1356 |
| 2 | 1792 | 0.1534 | 0.1290 |
| 3 | 1950 | 0.1459 | 0.1235 |
| 4 | 2113 | 0.1388 | 0.1231 |
| 5 | 2317 | 0.1299 | 0.1188 |

Is Kalshi's price honest? (1 hour(s) before close: price bucket, markets, avg price, how often YES won)

| bucket | n | avg price | YES won |
|---|---|---|---|
| 0.0-0.1 | 3628 | 0.017 | 0.006 |
| 0.1-0.2 | 289 | 0.146 | 0.107 |
| 0.2-0.3 | 176 | 0.246 | 0.222 |
| 0.3-0.4 | 140 | 0.343 | 0.407 |
| 0.4-0.5 | 137 | 0.448 | 0.416 |
| 0.5-0.6 | 108 | 0.535 | 0.500 |
| 0.6-0.7 | 71 | 0.646 | 0.563 |
| 0.7-0.8 | 62 | 0.745 | 0.758 |
| 0.8-0.9 | 37 | 0.840 | 0.892 |
| 0.9-1.0 | 6 | 0.949 | 0.833 |

Is Kalshi's price honest? (3 hour(s) before close: price bucket, markets, avg price, how often YES won)

| bucket | n | avg price | YES won |
|---|---|---|---|
| 0.0-0.1 | 3055 | 0.023 | 0.013 |
| 0.1-0.2 | 467 | 0.146 | 0.107 |
| 0.2-0.3 | 316 | 0.243 | 0.256 |
| 0.3-0.4 | 194 | 0.345 | 0.330 |
| 0.4-0.5 | 123 | 0.447 | 0.407 |
| 0.5-0.6 | 101 | 0.533 | 0.535 |
| 0.6-0.7 | 50 | 0.636 | 0.720 |
| 0.7-0.8 | 11 | 0.735 | 0.727 |
| 0.8-0.9 | 2 | 0.812 | 0.500 |
| 0.9-1.0 | 1 | 0.980 | 1.000 |

## KXINX: formula (index level 30 min old)


**Verdict: FAIL.** Out-of-sample: 132 trades, return -13.2% after fees, t = -1.7, 12 of 49 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks, t >= 2.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2025-W27 | nothing profitable yet | 0 | +0.00 |
| 2025-W28 | nothing profitable yet | 0 | +0.00 |
| 2025-W29 | nothing profitable yet | 0 | +0.00 |
| 2025-W30 | nothing profitable yet | 0 | +0.00 |
| 2025-W31 | nothing profitable yet | 0 | +0.00 |
| 2025-W32 | nothing profitable yet | 0 | +0.00 |
| 2025-W33 | 4h before close, VIX x0.9, formula weight 1.0, min edge 0.02, buys no | 5 | +0.04 |
| 2025-W34 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.02, buys both | 4 | -1.10 |
| 2025-W35 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.05, buys both | 4 | +1.11 |
| 2025-W36 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.05, buys both | 4 | +0.55 |
| 2025-W37 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.05, buys both | 3 | -0.20 |
| 2025-W38 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.05, buys both | 2 | +0.76 |
| 2025-W39 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.05, buys both | 4 | -1.56 |
| 2025-W40 | 2h before close, VIX x0.6, formula weight 1.0, min edge 0.05, buys yes | 2 | -0.27 |
| 2025-W41 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.05, buys no | 4 | +0.16 |
| 2025-W42 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.02, buys both | 4 | -0.98 |
| 2025-W43 | 5h before close, VIX x0.9, formula weight 1.0, min edge 0.08, buys both | 4 | -0.53 |
| 2025-W44 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.05, buys no | 3 | -0.22 |
| 2025-W45 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.02, buys both | 5 | +1.24 |
| 2025-W46 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.02, buys both | 5 | +0.59 |
| 2025-W47 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.02, buys both | 4 | -0.07 |
| 2025-W48 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.02, buys both | 3 | +0.06 |
| 2025-W49 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.02, buys both | 5 | +0.19 |
| 2025-W50 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.02, buys both | 5 | -0.31 |
| 2025-W51 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.02, buys both | 5 | +0.24 |
| 2025-W52 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.02, buys both | 3 | -0.16 |
| 2026-W01 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.02, buys both | 4 | +0.62 |
| 2026-W02 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.02, buys both | 4 | +0.29 |
| 2026-W03 | 3h before close, VIX x1.1, formula weight 1.0, min edge 0.02, buys both | 5 | -1.39 |
| 2026-W04 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 1 | -0.07 |
| 2026-W05 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 1 | -0.08 |
| 2026-W06 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 0 | +0.00 |
| 2026-W07 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 0 | +0.00 |
| 2026-W08 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 0 | +0.00 |
| 2026-W09 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 0 | +0.00 |
| 2026-W10 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 0 | +0.00 |
| 2026-W11 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 0 | +0.00 |
| 2026-W12 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 0 | +0.00 |
| 2026-W13 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 0 | +0.00 |
| 2026-W14 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 0 | +0.00 |
| 2026-W15 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 0 | +0.00 |
| 2026-W16 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 1 | -0.06 |
| 2026-W17 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 2 | -0.11 |
| 2026-W18 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 2 | -0.12 |
| 2026-W19 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 1 | -0.08 |
| 2026-W20 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 1 | -0.06 |
| 2026-W21 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 1 | -0.06 |
| 2026-W22 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 1 | -0.09 |
| 2026-W23 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 1 | -0.06 |
| 2026-W24 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 0 | +0.00 |
| 2026-W25 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys both | 1 | -0.57 |
| 2026-W26 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 0 | +0.00 |
| 2026-W27 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 1 | -0.08 |
| 2026-W28 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 1 | -0.07 |
| 2026-W29 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 1 | -0.07 |
| 2026-W30 | 4h before close, VIX x0.75, formula weight 0.5, min edge 0.03, buys yes | 0 | +0.00 |
| 2026-W31 | 4h before close, VIX x0.75, formula weight 0.5, min edge 0.03, buys yes | 0 | +0.00 |
| 2026-W32 | 4h before close, VIX x0.75, formula weight 0.5, min edge 0.03, buys yes | 2 | -0.32 |
| 2026-W33 | 5h before close, VIX x1.1, formula weight 0.5, min edge 0.05, buys both | 5 | -0.93 |
| 2026-W34 | 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 1 | -0.06 |
| 2026-W35 | 5h before close, VIX x1.1, formula weight 0.5, min edge 0.05, buys both | 4 | -1.46 |
| 2026-W36 | 5h before close, VIX x0.6, formula weight 0.75, min edge 0.05, buys yes | 0 | +0.00 |
| 2026-W37 | 5h before close, VIX x0.6, formula weight 0.75, min edge 0.05, buys yes | 0 | +0.00 |
| 2026-W38 | 5h before close, VIX x0.6, formula weight 0.75, min edge 0.05, buys yes | 0 | +0.00 |
| 2026-W39 | 5h before close, VIX x0.6, formula weight 0.75, min edge 0.05, buys yes | 0 | +0.00 |
| 2026-W40 | 5h before close, VIX x0.6, formula weight 0.75, min edge 0.05, buys yes | 1 | -0.07 |
| 2026-W41 | 5h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 1 | -0.10 |
| 2026-W42 | 5h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 2 | -0.12 |
| 2026-W43 | 5h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 0 | +0.00 |
| 2026-W44 | 5h before close, VIX x1.1, formula weight 0.5, min edge 0.05, buys both | 3 | -2.04 |
| 2026-W45 | 5h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 1 | -0.10 |
| 2026-W46 | 5h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 2 | -0.20 |
| 2026-W47 | 5h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 0 | +0.00 |
| 2026-W48 | 5h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 0 | +0.00 |
| 2026-W49 | 5h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 1 | -0.08 |
| 2026-W50 | 5h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 2 | -0.30 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 5h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 114 | +16.7% | 0.5 |
| 4h before close, VIX x0.75, formula weight 0.5, min edge 0.03, buys yes | 52 | +22.5% | 0.4 |
| 5h before close, VIX x0.6, formula weight 0.75, min edge 0.05, buys yes | 65 | +16.4% | 0.4 |
| 2h before close, VIX x1.1, formula weight 1.0, min edge 0.08, buys yes | 74 | +18.0% | 0.4 |
| 4h before close, VIX x0.75, formula weight 1.0, min edge 0.08, buys yes | 53 | +17.4% | 0.3 |
| 5h before close, VIX x1.1, formula weight 0.5, min edge 0.05, buys no | 250 | +1.5% | 0.3 |
| 5h before close, VIX x0.6, formula weight 1.0, min edge 0.05, buys yes | 150 | +8.0% | 0.3 |
| 4h before close, VIX x0.75, formula weight 0.75, min edge 0.05, buys yes | 69 | +13.2% | 0.3 |


## KXINX: market-only (buy a side in a price band)


**Verdict: FAIL.** Out-of-sample: 235 trades, return -1.6% after fees, t = -0.3, 30 of 63 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks, t >= 2.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2025-W27 | nothing profitable yet | 0 | +0.00 |
| 2025-W28 | nothing profitable yet | 0 | +0.00 |
| 2025-W29 | nothing profitable yet | 0 | +0.00 |
| 2025-W30 | nothing profitable yet | 0 | +0.00 |
| 2025-W31 | nothing profitable yet | 0 | +0.00 |
| 2025-W32 | nothing profitable yet | 0 | +0.00 |
| 2025-W33 | nothing profitable yet | 0 | +0.00 |
| 2025-W34 | 4h before close, buy the side priced 0.55-0.70 | 4 | +0.27 |
| 2025-W35 | 4h before close, buy the side priced 0.55-0.70 | 4 | -1.58 |
| 2025-W36 | 5h before close, buy the side priced 0.15-0.30 | 3 | +0.37 |
| 2025-W37 | 5h before close, buy the side priced 0.15-0.30 | 3 | -0.66 |
| 2025-W38 | 5h before close, buy the side priced 0.15-0.30 | 4 | -0.94 |
| 2025-W39 | nothing profitable yet | 0 | +0.00 |
| 2025-W40 | nothing profitable yet | 0 | +0.00 |
| 2025-W41 | 2h before close, buy the side priced 0.05-0.15 | 3 | -0.35 |
| 2025-W42 | 3h before close, buy the side priced 0.55-0.70 | 1 | +0.32 |
| 2025-W43 | 3h before close, buy the side priced 0.55-0.70 | 5 | +0.72 |
| 2025-W44 | 3h before close, buy the side priced 0.55-0.70 | 2 | +0.63 |
| 2025-W45 | 3h before close, buy the side priced 0.55-0.70 | 3 | +1.07 |
| 2025-W46 | 3h before close, buy the side priced 0.55-0.70 | 4 | +0.52 |
| 2025-W47 | 3h before close, buy the side priced 0.55-0.70 | 1 | +0.30 |
| 2025-W48 | 3h before close, buy the side priced 0.55-0.70 | 3 | -0.98 |
| 2025-W49 | 3h before close, buy the side priced 0.55-0.70 | 5 | -1.16 |
| 2025-W50 | 3h before close, buy the side priced 0.55-0.70 | 3 | -2.00 |
| 2025-W51 | 1h before close, buy the side priced 0.85-0.95 | 4 | -0.51 |
| 2025-W52 | 3h before close, buy the side priced 0.15-0.30 | 2 | +0.46 |
| 2026-W01 | 3h before close, buy the side priced 0.15-0.30 | 1 | -0.23 |
| 2026-W02 | 2h before close, buy the side priced 0.05-0.15 | 4 | -0.30 |
| 2026-W03 | 2h before close, buy the side priced 0.05-0.15 | 4 | +1.65 |
| 2026-W04 | 2h before close, buy the side priced 0.05-0.15 | 4 | -0.36 |
| 2026-W05 | 2h before close, buy the side priced 0.05-0.15 | 4 | -0.38 |
| 2026-W06 | 2h before close, buy the side priced 0.05-0.15 | 5 | -0.44 |
| 2026-W07 | 2h before close, buy the side priced 0.05-0.15 | 4 | -0.44 |
| 2026-W08 | 2h before close, buy the side priced 0.05-0.15 | 4 | -0.38 |
| 2026-W09 | 2h before close, buy the side priced 0.05-0.15 | 4 | -0.36 |
| 2026-W10 | 2h before close, buy the side priced 0.05-0.15 | 5 | +0.49 |
| 2026-W11 | 2h before close, buy the side priced 0.05-0.15 | 5 | +0.48 |
| 2026-W12 | 2h before close, buy the side priced 0.05-0.15 | 5 | +0.49 |
| 2026-W13 | 2h before close, buy the side priced 0.05-0.15 | 5 | -0.57 |
| 2026-W14 | 2h before close, buy the side priced 0.05-0.15 | 4 | -0.44 |
| 2026-W15 | 2h before close, buy the side priced 0.05-0.15 | 5 | -0.44 |
| 2026-W16 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.47 |
| 2026-W17 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.41 |
| 2026-W18 | nothing profitable yet | 0 | +0.00 |
| 2026-W19 | 3h before close, buy the side priced 0.55-0.70 | 4 | -0.60 |
| 2026-W20 | nothing profitable yet | 0 | +0.00 |
| 2026-W21 | 3h before close, buy the side priced 0.55-0.70 | 5 | +1.75 |
| 2026-W22 | 3h before close, buy the side priced 0.55-0.70 | 4 | -1.38 |
| 2026-W23 | 3h before close, buy the side priced 0.55-0.70 | 3 | +1.02 |
| 2026-W24 | 3h before close, buy the side priced 0.55-0.70 | 1 | +0.34 |
| 2026-W25 | 3h before close, buy the side priced 0.55-0.70 | 2 | -0.34 |
| 2026-W26 | 3h before close, buy the side priced 0.55-0.70 | 4 | +1.39 |
| 2026-W27 | 3h before close, buy the side priced 0.55-0.70 | 3 | -1.02 |
| 2026-W28 | 3h before close, buy the side priced 0.55-0.70 | 4 | -0.62 |
| 2026-W29 | 3h before close, buy the side priced 0.55-0.70 | 5 | +1.91 |
| 2026-W30 | 3h before close, buy the side priced 0.55-0.70 | 5 | +0.82 |
| 2026-W31 | 3h before close, buy the side priced 0.55-0.70 | 2 | +0.73 |
| 2026-W32 | 3h before close, buy the side priced 0.55-0.70 | 4 | -1.59 |
| 2026-W33 | 3h before close, buy the side priced 0.55-0.70 | 5 | +0.68 |
| 2026-W34 | 3h before close, buy the side priced 0.55-0.70 | 4 | -1.66 |
| 2026-W35 | 3h before close, buy the side priced 0.55-0.70 | 5 | -0.21 |
| 2026-W36 | 3h before close, buy the side priced 0.55-0.70 | 4 | +0.41 |
| 2026-W37 | 3h before close, buy the side priced 0.55-0.70 | 4 | +0.37 |
| 2026-W38 | 3h before close, buy the side priced 0.55-0.70 | 4 | -1.51 |
| 2026-W39 | 3h before close, buy the side priced 0.55-0.70 | 2 | -0.34 |
| 2026-W40 | 3h before close, buy the side priced 0.55-0.70 | 4 | +0.43 |
| 2026-W41 | 3h before close, buy the side priced 0.55-0.70 | 4 | -0.51 |
| 2026-W42 | 3h before close, buy the side priced 0.55-0.70 | 5 | +0.82 |
| 2026-W43 | 3h before close, buy the side priced 0.55-0.70 | 4 | +0.37 |
| 2026-W44 | 3h before close, buy the side priced 0.55-0.70 | 2 | +0.62 |
| 2026-W45 | 3h before close, buy the side priced 0.55-0.70 | 3 | +1.13 |
| 2026-W46 | 3h before close, buy the side priced 0.55-0.70 | 5 | +0.72 |
| 2026-W47 | 3h before close, buy the side priced 0.55-0.70 | 0 | +0.00 |
| 2026-W48 | 3h before close, buy the side priced 0.55-0.70 | 0 | +0.00 |
| 2026-W49 | 3h before close, buy the side priced 0.55-0.70 | 4 | +0.23 |
| 2026-W50 | 3h before close, buy the side priced 0.55-0.70 | 3 | -0.05 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 3h before close, buy the side priced 0.55-0.70 | 259 | +2.9% | 0.6 |
| 4h before close, buy the side priced 0.30-0.45 | 274 | -6.2% | -0.8 |
| 5h before close, buy the side priced 0.55-0.70 | 199 | -6.6% | -1.2 |
| 1h before close, buy the side priced 0.30-0.45 | 251 | -9.6% | -1.2 |
| 2h before close, buy the side priced 0.55-0.70 | 236 | -6.3% | -1.3 |
| 3h before close, buy the side priced 0.85-0.95 | 301 | -2.6% | -1.3 |
| 4h before close, buy the side priced 0.55-0.70 | 232 | -6.5% | -1.3 |
| 4h before close, buy the side priced 0.85-0.95 | 327 | -2.7% | -1.4 |
