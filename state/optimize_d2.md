# Walk-forward strategy search

Goal: >= +3% return after fees and spread, on >= 300 out-of-sample trades, profitable in >= 67% of out-of-sample months.

Each month is traded with settings picked using only the months before it.
**Verdict:** price-only: fail (1784 out-of-sample trades, +0.2%); forecast: fail (418 out-of-sample trades, -8.1%)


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

Out-of-sample result: **418 trades, return -8.1% after fees (P&L -16.15 on 1-contract bets), t = -1.9, 2 of 11 months profitable** -> does not pass the goal

| test month | settings chosen from earlier months only | trades | P&L |
|---|---|---|---|
| 2026-02 | spread x1.0, model weight 1.0, min edge 0.09, 9h before close, buys no | 151 | -2.26 |
| 2026-03 | spread x0.9, model weight 1.0, min edge 0.12, 9h before close, buys no | 179 | -9.09 |
| 2026-04 | spread x0.6, model weight 0.75, min edge 0.12, 6h before close, buys yes | 12 | +0.43 |
| 2026-05 | spread x0.4, model weight 0.5, min edge 0.09, 6h before close, buys both | 16 | -2.45 |
| 2026-06 | spread x0.9, model weight 1.0, min edge 0.12, 6h before close, buys yes | 16 | -2.28 |
| 2026-07 | spread x1.25, model weight 0.25, min edge 0.12, 3h before close, buys no | 6 | -0.47 |
| 2026-08 | spread x1.0, model weight 0.25, min edge 0.12, 3h before close, buys no | 1 | -0.06 |
| 2026-09 | spread x1.25, model weight 0.25, min edge 0.09, 24h before close, buys yes | 6 | -0.52 |
| 2026-10 | spread x1.25, model weight 0.25, min edge 0.09, 24h before close, buys yes | 10 | -0.14 |
| 2026-11 | spread x1.25, model weight 0.25, min edge 0.09, 24h before close, buys yes | 17 | +1.11 |
| 2026-12 | spread x0.75, model weight 0.25, min edge 0.12, 24h before close, buys yes | 4 | -0.42 |

Best settings over the whole period (in-sample, for reference only):

| settings | trades | return | t | months profitable |
|---|---|---|---|---|
| spread x1.25, model weight 0.25, min edge 0.09, 24h before close, buys yes | 140 | +27.2% | 1.1 | 8/12 |
| spread x1.0, model weight 0.25, min edge 0.09, 24h before close, buys yes | 148 | +16.6% | 0.7 | 8/12 |
| spread x1.25, model weight 0.25, min edge 0.09, 30h before close, buys yes | 127 | +13.7% | 0.5 | 7/12 |
| spread x0.9, model weight 0.25, min edge 0.09, 30h before close, buys yes | 139 | +10.0% | 0.4 | 7/12 |
| spread x0.9, model weight 0.25, min edge 0.09, 24h before close, buys yes | 151 | +8.8% | 0.4 | 7/12 |
| spread x1.25, model weight 0.25, min edge 0.06, 12h before close, buys yes | 180 | +7.4% | 0.4 | 7/13 |
| spread x0.75, model weight 0.25, min edge 0.09, 24h before close, buys yes | 155 | +7.2% | 0.4 | 7/12 |
| spread x1.25, model weight 0.25, min edge 0.12, 3h before close, buys no | 102 | +10.9% | 0.3 | 4/12 |
| spread x1.25, model weight 0.25, min edge 0.12, 3h before close, buys both | 103 | +10.3% | 0.3 | 4/12 |
| spread x0.5, model weight 0.25, min edge 0.12, 3h before close, buys both | 109 | +7.4% | 0.3 | 4/13 |

