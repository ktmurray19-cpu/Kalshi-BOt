# Walk-forward strategy search

Goal: >= +3% return after fees and spread, on >= 300 out-of-sample trades, profitable in >= 67% of out-of-sample months.

Each month is traded with settings picked using only the months before it.
**Verdict:** price-only: fail (1784 out-of-sample trades, +0.2%); forecast: fail (3351 out-of-sample trades, +4.0%)


## Price-only rules

Out-of-sample result: **1784 trades, return +0.2% after fees (P&L +5.32 on 1-contract bets), t = 1.0, 8 of 11 months profitable** -> does not pass the goal

| test month | settings chosen from earlier months only | trades | P&L |
|---|---|---|---|
| 2026-02 | buy YES on between brackets priced 0.90-0.97, 9h before close | 59 | -0.43 |
| 2026-03 | buy NO on tail brackets priced 0.97-0.99, 30h before close | 470 | +5.29 |
| 2026-04 | buy NO on tail brackets priced 0.97-0.99, 24h before close | 447 | +2.47 |
| 2026-05 | buy NO on tail brackets priced 0.97-0.99, 24h before close | 366 | +1.60 |
| 2026-06 | buy NO on tail brackets priced 0.97-0.99, 24h before close | 277 | -3.52 |
| 2026-07 | buy NO on tail brackets priced 0.97-0.99, 6h before close | 3 | +0.04 |
| 2026-08 | buy NO on tail brackets priced 0.97-0.99, 6h before close | 3 | +0.02 |
| 2026-09 | buy NO on tail brackets priced 0.97-0.99, 6h before close | 2 | +0.02 |
| 2026-10 | buy NO on tail brackets priced 0.97-0.99, 6h before close | 1 | +0.01 |
| 2026-11 | buy NO on tail brackets priced 0.97-0.99, 6h before close | 2 | -0.96 |
| 2026-12 | buy NO on tail brackets priced 0.97-0.99, 30h before close | 154 | +0.80 |

Best settings over the whole period (in-sample, for reference only):

| settings | trades | return | t | months profitable |
|---|---|---|---|---|
| buy NO on tail brackets priced 0.97-0.99, 30h before close | 4708 | +0.5% | 3.9 | 12/14 |
| buy NO on tail brackets priced 0.97-0.99, 24h before close | 4311 | +0.4% | 2.9 | 11/14 |
| buy NO on tail brackets priced 0.97-0.99, 9h before close | 597 | +0.8% | 2.3 | 10/13 |
| buy YES on between brackets priced 0.90-0.97, 12h before close | 224 | +2.9% | 2.2 | 9/13 |
| buy YES on tail brackets priced 0.90-0.97, 12h before close | 120 | +3.0% | 1.8 | 9/13 |
| buy YES on tail brackets priced 0.97-0.99, 9h before close | 172 | +1.0% | 1.8 | 12/13 |
| buy YES on tail brackets priced 0.65-0.80, 24h before close | 147 | +7.7% | 1.7 | 9/13 |
| buy NO on between brackets priced 0.97-0.99, 9h before close | 2493 | +0.3% | 1.7 | 10/14 |
| buy YES on tail brackets priced 0.35-0.50, 24h before close | 322 | +10.5% | 1.6 | 9/13 |
| buy YES on between brackets priced 0.65-0.80, 30h before close | 356 | +4.6% | 1.4 | 8/10 |

## The bot's forecast strategy

Out-of-sample result: **3351 trades, return +4.0% after fees (P&L +45.13 on 1-contract bets), t = 1.8, 7 of 11 months profitable** -> does not pass the goal

| test month | settings chosen from earlier months only | trades | P&L |
|---|---|---|---|
| 2026-02 | spread x0.5, model weight 0.5, min edge 0.04, 30h before close, buys both | 376 | +7.14 |
| 2026-03 | spread x0.5, model weight 0.5, min edge 0.04, 30h before close, buys both | 452 | +21.92 |
| 2026-04 | spread x0.5, model weight 0.25, min edge 0.02, 30h before close, buys both | 332 | +9.50 |
| 2026-05 | spread x0.5, model weight 0.5, min edge 0.04, 30h before close, buys both | 427 | +10.24 |
| 2026-06 | spread x0.5, model weight 0.25, min edge 0.02, 30h before close, buys both | 323 | +1.78 |
| 2026-07 | spread x0.5, model weight 0.5, min edge 0.04, 30h before close, buys both | 459 | +17.15 |
| 2026-08 | spread x0.5, model weight 0.5, min edge 0.04, 30h before close, buys both | 438 | +5.32 |
| 2026-09 | spread x0.4, model weight 0.25, min edge 0.02, 30h before close, buys both | 384 | -21.56 |
| 2026-10 | spread x1.0, model weight 0.25, min edge 0.04, 30h before close, buys yes | 56 | -0.24 |
| 2026-11 | spread x1.0, model weight 0.5, min edge 0.09, 30h before close, buys yes | 84 | -4.13 |
| 2026-12 | spread x1.0, model weight 0.25, min edge 0.04, 30h before close, buys yes | 20 | -1.99 |

Best settings over the whole period (in-sample, for reference only):

| settings | trades | return | t | months profitable |
|---|---|---|---|---|
| spread x1.0, model weight 0.25, min edge 0.04, 30h before close, buys yes | 660 | +37.1% | 3.5 | 9/14 |
| spread x1.0, model weight 0.5, min edge 0.09, 30h before close, buys yes | 716 | +32.3% | 3.3 | 10/14 |
| spread x0.9, model weight 0.25, min edge 0.04, 30h before close, buys yes | 695 | +33.9% | 3.3 | 10/14 |
| spread x0.75, model weight 0.5, min edge 0.12, 30h before close, buys yes | 397 | +38.9% | 3.1 | 9/13 |
| spread x0.9, model weight 0.75, min edge 0.12, 30h before close, buys yes | 1113 | +22.6% | 2.9 | 10/14 |
| spread x0.9, model weight 0.5, min edge 0.09, 30h before close, buys yes | 779 | +26.3% | 2.8 | 8/14 |
| spread x0.6, model weight 0.25, min edge 0.06, 30h before close, buys yes | 499 | +33.2% | 2.8 | 9/14 |
| spread x0.9, model weight 0.5, min edge 0.12, 30h before close, buys yes | 313 | +37.1% | 2.7 | 8/14 |
| spread x1.0, model weight 0.25, min edge 0.06, 30h before close, buys yes | 256 | +45.3% | 2.6 | 10/13 |
| spread x0.75, model weight 0.25, min edge 0.04, 30h before close, buys yes | 880 | +23.1% | 2.6 | 9/14 |

