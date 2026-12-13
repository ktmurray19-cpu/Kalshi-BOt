# Walk-forward strategy search

Goal: >= +3% return after fees and spread, on >= 300 out-of-sample trades, profitable in >= 67% of out-of-sample months.

Each month is traded with settings picked using only the months before it.
**Verdict:** price-only: fail (0 out-of-sample trades, +0.0%)


## Price-only rules

Out-of-sample result: **0 trades, return +0.0% after fees (P&L +0.00 on 1-contract bets), t = 0.0, 0 of 0 months profitable** -> does not pass the goal

| test month | settings chosen from earlier months only | trades | P&L |
|---|---|---|---|

Best settings over the whole period (in-sample, for reference only):

| settings | trades | return | t | months profitable |
|---|---|---|---|---|
| buy NO on tail brackets priced 0.97-0.99, 30h before close | 1012 | +0.6% | 3.0 | 3/3 |
| buy YES on between brackets priced 0.90-0.97, 12h before close | 116 | +3.9% | 2.5 | 3/3 |
| buy YES on between brackets priced 0.65-0.80, 24h before close | 335 | +7.1% | 2.2 | 3/3 |
| buy NO on tail brackets priced 0.97-0.99, 24h before close | 776 | +0.6% | 2.2 | 3/3 |
| buy YES on between brackets priced 0.65-0.80, 30h before close | 258 | +7.0% | 1.9 | 3/3 |
| buy NO on tail brackets priced 0.97-0.99, 18h before close | 588 | +0.4% | 1.2 | 2/3 |
| buy YES on between brackets priced 0.65-0.80, 18h before close | 369 | +3.5% | 1.1 | 2/3 |
| buy YES on between brackets priced 0.80-0.90, 12h before close | 202 | +2.2% | 0.8 | 2/3 |
| buy NO on tail brackets priced 0.90-0.97, 30h before close | 223 | +0.2% | 0.1 | 1/3 |
| buy YES on tail brackets priced 0.20-0.35, 30h before close | 106 | -1.1% | -0.1 | 2/3 |

