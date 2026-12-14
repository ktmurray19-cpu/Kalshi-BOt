# Stock index markets: summary

| market | formula | market-only |
|---|---|---|
| KXNASDAQ100 | FAIL | FAIL |

# KXNASDAQ100: daily close (^NDX)

389 settled days, 2025-W23 to 2026-W51; ^NDX and ^VXN hourly bars from Yahoo.

Accuracy on brackets in play (Brier, lower is better): formula vs Kalshi's own price

| hours before close | checks | formula | Kalshi |
|---|---|---|---|
| 1 | 1597 | 0.1556 | 0.1336 |
| 2 | 1855 | 0.1457 | 0.1259 |
| 3 | 1995 | 0.1398 | 0.1237 |
| 4 | 2199 | 0.1302 | 0.1206 |
| 5 | 2390 | 0.1212 | 0.1129 |

Is Kalshi's price honest? (1 hour(s) before close: price bucket, markets, avg price, how often YES won)

| bucket | n | avg price | YES won |
|---|---|---|---|
| 0.0-0.1 | 2747 | 0.021 | 0.009 |
| 0.1-0.2 | 351 | 0.149 | 0.142 |
| 0.2-0.3 | 231 | 0.246 | 0.212 |
| 0.3-0.4 | 154 | 0.345 | 0.305 |
| 0.4-0.5 | 133 | 0.448 | 0.444 |
| 0.5-0.6 | 139 | 0.532 | 0.475 |
| 0.6-0.7 | 67 | 0.641 | 0.582 |
| 0.7-0.8 | 35 | 0.745 | 0.686 |
| 0.8-0.9 | 18 | 0.842 | 0.833 |
| 0.9-1.0 | 11 | 0.953 | 1.000 |

Is Kalshi's price honest? (3 hour(s) before close: price bucket, markets, avg price, how often YES won)

| bucket | n | avg price | YES won |
|---|---|---|---|
| 0.0-0.1 | 2520 | 0.028 | 0.020 |
| 0.1-0.2 | 524 | 0.145 | 0.135 |
| 0.2-0.3 | 382 | 0.243 | 0.225 |
| 0.3-0.4 | 197 | 0.345 | 0.355 |
| 0.4-0.5 | 126 | 0.443 | 0.468 |
| 0.5-0.6 | 64 | 0.529 | 0.484 |
| 0.6-0.7 | 16 | 0.634 | 0.562 |
| 0.7-0.8 | 3 | 0.748 | 0.667 |
| 0.8-0.9 | 1 | 0.865 | 1.000 |
| 0.9-1.0 | 4 | 0.982 | 1.000 |

## KXNASDAQ100: formula (index level 30 min old)


**Verdict: FAIL.** Out-of-sample: 134 trades, return -12.6% after fees, t = -1.1, 17 of 49 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks, t >= 2.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2025-W27 | nothing profitable yet | 0 | +0.00 |
| 2025-W28 | nothing profitable yet | 0 | +0.00 |
| 2025-W29 | nothing profitable yet | 0 | +0.00 |
| 2025-W30 | nothing profitable yet | 0 | +0.00 |
| 2025-W31 | nothing profitable yet | 0 | +0.00 |
| 2025-W32 | nothing profitable yet | 0 | +0.00 |
| 2025-W33 | nothing profitable yet | 0 | +0.00 |
| 2025-W34 | nothing profitable yet | 0 | +0.00 |
| 2025-W35 | nothing profitable yet | 0 | +0.00 |
| 2025-W36 | 2h before close, VIX x0.6, formula weight 1.0, min edge 0.02, buys yes | 4 | +1.59 |
| 2025-W37 | 2h before close, VIX x0.6, formula weight 1.0, min edge 0.05, buys yes | 4 | -0.44 |
| 2025-W38 | 2h before close, VIX x0.6, formula weight 1.0, min edge 0.05, buys yes | 3 | -0.22 |
| 2025-W39 | 2h before close, VIX x0.6, formula weight 1.0, min edge 0.05, buys yes | 2 | -0.22 |
| 2025-W40 | 4h before close, VIX x0.9, formula weight 0.5, min edge 0.05, buys both | 4 | -0.09 |
| 2025-W41 | 4h before close, VIX x0.6, formula weight 1.0, min edge 0.05, buys yes | 4 | -0.27 |
| 2025-W42 | 4h before close, VIX x0.6, formula weight 1.0, min edge 0.05, buys yes | 3 | -0.24 |
| 2025-W43 | 4h before close, VIX x0.6, formula weight 1.0, min edge 0.05, buys yes | 4 | -0.29 |
| 2025-W44 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 2 | +0.15 |
| 2025-W45 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 1 | +0.59 |
| 2025-W46 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 1 | +0.55 |
| 2025-W47 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 0 | +0.00 |
| 2025-W48 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 3 | -0.34 |
| 2025-W49 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 2 | +0.20 |
| 2025-W50 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 1 | -0.50 |
| 2025-W51 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 3 | +0.54 |
| 2025-W52 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 4 | -0.99 |
| 2026-W01 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 2 | +1.25 |
| 2026-W02 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 4 | +0.34 |
| 2026-W03 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 3 | +0.77 |
| 2026-W04 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 1 | -0.42 |
| 2026-W05 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 2 | -0.67 |
| 2026-W06 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 0 | +0.00 |
| 2026-W07 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 0 | +0.00 |
| 2026-W08 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 0 | +0.00 |
| 2026-W09 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 2 | -1.01 |
| 2026-W10 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 1 | +0.56 |
| 2026-W11 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 0 | +0.00 |
| 2026-W12 | 2h before close, VIX x0.6, formula weight 0.75, min edge 0.08, buys no | 2 | -0.10 |
| 2026-W13 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 0 | +0.00 |
| 2026-W14 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 0 | +0.00 |
| 2026-W15 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 1 | -0.52 |
| 2026-W16 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 2 | +1.18 |
| 2026-W17 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 1 | -0.44 |
| 2026-W18 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 1 | -0.43 |
| 2026-W19 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 3 | -0.38 |
| 2026-W20 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 1 | -0.53 |
| 2026-W21 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 0 | +0.00 |
| 2026-W22 | 2h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 1 | -0.40 |
| 2026-W23 | 1h before close, VIX x0.6, formula weight 1.0, min edge 0.02, buys yes | 4 | -0.27 |
| 2026-W24 | 1h before close, VIX x0.6, formula weight 1.0, min edge 0.02, buys yes | 4 | -0.48 |
| 2026-W25 | 2h before close, VIX x0.6, formula weight 0.75, min edge 0.03, buys both | 3 | -0.88 |
| 2026-W26 | 2h before close, VIX x0.6, formula weight 0.75, min edge 0.03, buys both | 3 | -0.12 |
| 2026-W27 | 1h before close, VIX x0.6, formula weight 1.0, min edge 0.02, buys yes | 3 | -0.22 |
| 2026-W28 | 1h before close, VIX x0.6, formula weight 1.0, min edge 0.02, buys yes | 5 | -0.52 |
| 2026-W29 | 1h before close, VIX x0.6, formula weight 1.0, min edge 0.02, buys yes | 4 | +0.41 |
| 2026-W30 | 1h before close, VIX x0.6, formula weight 1.0, min edge 0.02, buys yes | 5 | +0.49 |
| 2026-W31 | 1h before close, VIX x0.6, formula weight 1.0, min edge 0.02, buys yes | 5 | -0.45 |
| 2026-W32 | 1h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys both | 0 | +0.00 |
| 2026-W33 | 1h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys both | 2 | +0.27 |
| 2026-W34 | 1h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys both | 4 | -0.74 |
| 2026-W35 | 1h before close, VIX x0.6, formula weight 1.0, min edge 0.02, buys yes | 5 | -0.50 |
| 2026-W36 | 4h before close, VIX x0.9, formula weight 0.5, min edge 0.08, buys both | 3 | +0.11 |
| 2026-W37 | 1h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys both | 3 | -0.20 |
| 2026-W38 | 1h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys both | 2 | +0.46 |
| 2026-W39 | 1h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys both | 2 | +0.23 |
| 2026-W40 | 1h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys both | 0 | +0.00 |
| 2026-W41 | 1h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys both | 4 | -1.65 |
| 2026-W42 | 4h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 0 | +0.00 |
| 2026-W43 | 4h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 0 | +0.00 |
| 2026-W44 | 4h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 0 | +0.00 |
| 2026-W45 | 4h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 1 | -0.07 |
| 2026-W46 | 4h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 0 | +0.00 |
| 2026-W47 | 4h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 0 | +0.00 |
| 2026-W48 | 4h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 0 | +0.00 |
| 2026-W49 | 4h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 0 | +0.00 |
| 2026-W50 | 4h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 0 | +0.00 |
| 2026-W51 | 4h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 0 | +0.00 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 4h before close, VIX x0.6, formula weight 0.5, min edge 0.02, buys yes | 76 | +26.3% | 0.6 |
| 1h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys both | 137 | +4.0% | 0.4 |
| 4h before close, VIX x0.6, formula weight 0.75, min edge 0.05, buys yes | 50 | +15.3% | 0.3 |
| 1h before close, VIX x0.6, formula weight 0.5, min edge 0.08, buys no | 135 | +3.3% | 0.3 |
| 4h before close, VIX x0.6, formula weight 0.75, min edge 0.03, buys yes | 141 | +7.9% | 0.3 |
| 4h before close, VIX x0.75, formula weight 1.0, min edge 0.05, buys yes | 105 | +9.5% | 0.3 |
| 4h before close, VIX x0.6, formula weight 1.0, min edge 0.05, buys yes | 127 | +7.2% | 0.2 |
| 4h before close, VIX x0.9, formula weight 0.5, min edge 0.08, buys both | 120 | +1.8% | 0.2 |


## KXNASDAQ100: market-only (buy a side in a price band)


**Verdict: FAIL.** Out-of-sample: 301 trades, return -8.8% after fees, t = -1.4, 31 of 69 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks, t >= 2.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2025-W27 | nothing profitable yet | 0 | +0.00 |
| 2025-W28 | nothing profitable yet | 0 | +0.00 |
| 2025-W29 | nothing profitable yet | 0 | +0.00 |
| 2025-W30 | nothing profitable yet | 0 | +0.00 |
| 2025-W31 | nothing profitable yet | 0 | +0.00 |
| 2025-W32 | nothing profitable yet | 0 | +0.00 |
| 2025-W33 | nothing profitable yet | 0 | +0.00 |
| 2025-W34 | 5h before close, buy the side priced 0.05-0.15 | 4 | +0.64 |
| 2025-W35 | 3h before close, buy the side priced 0.85-0.95 | 4 | +0.37 |
| 2025-W36 | 3h before close, buy the side priced 0.85-0.95 | 4 | +0.35 |
| 2025-W37 | 3h before close, buy the side priced 0.85-0.95 | 4 | +0.25 |
| 2025-W38 | 3h before close, buy the side priced 0.85-0.95 | 5 | +0.44 |
| 2025-W39 | 3h before close, buy the side priced 0.85-0.95 | 2 | +0.22 |
| 2025-W40 | 3h before close, buy the side priced 0.85-0.95 | 3 | -0.64 |
| 2025-W41 | 3h before close, buy the side priced 0.85-0.95 | 4 | +0.37 |
| 2025-W42 | 3h before close, buy the side priced 0.85-0.95 | 4 | -0.65 |
| 2025-W43 | 3h before close, buy the side priced 0.85-0.95 | 4 | +0.37 |
| 2025-W44 | 3h before close, buy the side priced 0.85-0.95 | 4 | -0.65 |
| 2025-W45 | 4h before close, buy the side priced 0.15-0.30 | 5 | -1.12 |
| 2025-W46 | 3h before close, buy the side priced 0.85-0.95 | 4 | +0.37 |
| 2025-W47 | 3h before close, buy the side priced 0.85-0.95 | 5 | -0.51 |
| 2025-W48 | 3h before close, buy the side priced 0.85-0.95 | 3 | -0.69 |
| 2025-W49 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.48 |
| 2025-W50 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.49 |
| 2025-W51 | 3h before close, buy the side priced 0.85-0.95 | 5 | +0.45 |
| 2025-W52 | 3h before close, buy the side priced 0.85-0.95 | 0 | +0.00 |
| 2026-W01 | 3h before close, buy the side priced 0.85-0.95 | 2 | -0.86 |
| 2026-W02 | 3h before close, buy the side priced 0.85-0.95 | 3 | +0.31 |
| 2026-W03 | 3h before close, buy the side priced 0.85-0.95 | 4 | -1.64 |
| 2026-W04 | 2h before close, buy the side priced 0.30-0.45 | 3 | -1.30 |
| 2026-W05 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.45 |
| 2026-W06 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.46 |
| 2026-W07 | 5h before close, buy the side priced 0.05-0.15 | 4 | +0.63 |
| 2026-W08 | 5h before close, buy the side priced 0.05-0.15 | 3 | -0.32 |
| 2026-W09 | 5h before close, buy the side priced 0.05-0.15 | 4 | -0.40 |
| 2026-W10 | 5h before close, buy the side priced 0.05-0.15 | 4 | -0.41 |
| 2026-W11 | 3h before close, buy the side priced 0.85-0.95 | 5 | -1.51 |
| 2026-W12 | 5h before close, buy the side priced 0.05-0.15 | 4 | +0.56 |
| 2026-W13 | 5h before close, buy the side priced 0.05-0.15 | 5 | +0.48 |
| 2026-W14 | 5h before close, buy the side priced 0.05-0.15 | 4 | +0.61 |
| 2026-W15 | 5h before close, buy the side priced 0.05-0.15 | 5 | +0.46 |
| 2026-W16 | 5h before close, buy the side priced 0.05-0.15 | 5 | +0.41 |
| 2026-W17 | 5h before close, buy the side priced 0.05-0.15 | 5 | +0.50 |
| 2026-W18 | 5h before close, buy the side priced 0.05-0.15 | 5 | +0.45 |
| 2026-W19 | 5h before close, buy the side priced 0.05-0.15 | 5 | +0.48 |
| 2026-W20 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.55 |
| 2026-W21 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.54 |
| 2026-W22 | 5h before close, buy the side priced 0.05-0.15 | 3 | -0.33 |
| 2026-W23 | 5h before close, buy the side priced 0.05-0.15 | 4 | -0.44 |
| 2026-W24 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.53 |
| 2026-W25 | 5h before close, buy the side priced 0.05-0.15 | 4 | -0.42 |
| 2026-W26 | 5h before close, buy the side priced 0.05-0.15 | 5 | +0.49 |
| 2026-W27 | 5h before close, buy the side priced 0.05-0.15 | 4 | +0.57 |
| 2026-W28 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.51 |
| 2026-W29 | 5h before close, buy the side priced 0.05-0.15 | 5 | +0.43 |
| 2026-W30 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.50 |
| 2026-W31 | 5h before close, buy the side priced 0.05-0.15 | 5 | +0.44 |
| 2026-W32 | 5h before close, buy the side priced 0.05-0.15 | 5 | +0.47 |
| 2026-W33 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.54 |
| 2026-W34 | 5h before close, buy the side priced 0.05-0.15 | 5 | +0.44 |
| 2026-W35 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.53 |
| 2026-W36 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.49 |
| 2026-W37 | 5h before close, buy the side priced 0.05-0.15 | 4 | -0.47 |
| 2026-W38 | 5h before close, buy the side priced 0.05-0.15 | 5 | +1.45 |
| 2026-W39 | 5h before close, buy the side priced 0.05-0.15 | 5 | +0.40 |
| 2026-W40 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.56 |
| 2026-W41 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.50 |
| 2026-W42 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.48 |
| 2026-W43 | 5h before close, buy the side priced 0.05-0.15 | 5 | +0.45 |
| 2026-W44 | 5h before close, buy the side priced 0.05-0.15 | 5 | +0.41 |
| 2026-W45 | 5h before close, buy the side priced 0.05-0.15 | 4 | -0.43 |
| 2026-W46 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.57 |
| 2026-W47 | 5h before close, buy the side priced 0.05-0.15 | 4 | +0.59 |
| 2026-W48 | 5h before close, buy the side priced 0.05-0.15 | 4 | -0.42 |
| 2026-W49 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.55 |
| 2026-W50 | 5h before close, buy the side priced 0.05-0.15 | 5 | -0.57 |
| 2026-W51 | 5h before close, buy the side priced 0.05-0.15 | 1 | -0.12 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 5h before close, buy the side priced 0.05-0.15 | 361 | +1.2% | 0.1 |
| 4h before close, buy the side priced 0.05-0.15 | 361 | -7.0% | -0.5 |
| 3h before close, buy the side priced 0.05-0.15 | 359 | -13.1% | -0.9 |
| 3h before close, buy the side priced 0.85-0.95 | 314 | -2.0% | -1.0 |
| 5h before close, buy the side priced 0.55-0.70 | 112 | -7.9% | -1.1 |
| 3h before close, buy the side priced 0.70-0.85 | 282 | -3.8% | -1.2 |
| 4h before close, buy the side priced 0.70-0.85 | 287 | -3.9% | -1.2 |
| 3h before close, buy the side priced 0.15-0.30 | 307 | -13.7% | -1.3 |
