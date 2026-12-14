# Learned crypto model: summary

| market | verdict |
|---|---|
| KXBTC15M | FAIL |
| KXETH15M | FAIL |
| KXSOL15M | FAIL |

# KXBTC15M: learned model

5296 markets; spot = Coinbase + Bitstamp; options volatility yes.

Accuracy on weeks the model never saw (log-loss, lower is better): model vs Kalshi's price

| minutes left | checks | model | Kalshi | model better by |
|---|---|---|---|---|
| 13 | 4064 | 0.6351 | 0.6349 | -0.0% |
| 10 | 4064 | 0.5681 | 0.5679 | -0.0% |
| 7 | 4064 | 0.4691 | 0.4680 | -0.2% |
| 5 | 4064 | 0.4006 | 0.4002 | -0.1% |
| 3 | 4064 | 0.2876 | 0.2873 | -0.1% |
| 2 | 4064 | 0.2190 | 0.2184 | -0.3% |

Latest learned weights (how much each input matters):

| minutes left | const | z_fast | z_slow | z_iv | mom1 | mom5 | kalshi |
|---|---|---|---|---|---|---|---|
| 13 | -0.06 | +0.58 | -0.08 | -0.18 | +0.02 | -0.08 | +0.83 |
| 10 | -0.07 | +0.28 | -0.10 | -0.04 | -0.01 | +0.32 | +0.65 |
| 7 | -0.04 | +0.34 | +0.27 | -0.09 | -0.01 | +0.09 | +0.71 |
| 5 | -0.02 | +0.31 | +0.19 | -0.01 | +0.06 | +0.07 | +0.72 |
| 3 | +0.05 | -0.04 | +0.49 | -0.05 | +0.08 | +0.08 | +0.80 |
| 2 | +0.06 | -0.31 | +0.36 | -0.00 | +0.02 | +0.04 | +0.99 |

**Verdict: FAIL.** Out-of-sample: 501 trades, return -3.4% after fees, t = -0.7, 3 of 6 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks, t >= 2.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | nothing profitable yet | 0 | +0.00 |
| 2026-W46 | 13 min left, model edge >= 0.01, buys both | 285 | -4.52 |
| 2026-W47 | 5 min left, model edge >= 0.02, buys no | 48 | +3.76 |
| 2026-W48 | 5 min left, model edge >= 0.02, buys no | 86 | -4.92 |
| 2026-W49 | 7 min left, model edge >= 0.02, buys yes | 15 | -2.45 |
| 2026-W50 | 10 min left, model edge >= 0.02, buys no | 64 | +0.42 |
| 2026-W51 | 10 min left, model edge >= 0.02, buys no | 3 | +0.27 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 10 min left, model edge >= 0.02, buys no | 658 | +5.7% | 1.4 |
| 5 min left, model edge >= 0.02, buys no | 324 | +6.6% | 1.2 |
| 7 min left, model edge >= 0.02, buys yes | 170 | +9.7% | 1.1 |
| 10 min left, model edge >= 0.02, buys both | 741 | +3.7% | 1.0 |
| 3 min left, model edge >= 0.03, buys no | 69 | +8.4% | 0.8 |
| 5 min left, model edge >= 0.01, buys no | 702 | +2.8% | 0.8 |
| 13 min left, model edge >= 0.01, buys both | 1122 | +2.4% | 0.8 |
| 10 min left, model edge >= 0.03, buys no | 304 | +4.9% | 0.8 |


# KXETH15M: learned model

5297 markets; spot = Coinbase + Bitstamp; options volatility yes.

Accuracy on weeks the model never saw (log-loss, lower is better): model vs Kalshi's price

| minutes left | checks | model | Kalshi | model better by |
|---|---|---|---|---|
| 13 | 4065 | 0.6275 | 0.6269 | -0.1% |
| 10 | 4065 | 0.5591 | 0.5579 | -0.2% |
| 7 | 4065 | 0.4605 | 0.4594 | -0.2% |
| 5 | 4065 | 0.3782 | 0.3770 | -0.3% |
| 3 | 4065 | 0.2668 | 0.2664 | -0.1% |
| 2 | 4065 | 0.2078 | 0.2069 | -0.5% |

Latest learned weights (how much each input matters):

| minutes left | const | z_fast | z_slow | z_iv | mom1 | mom5 | kalshi |
|---|---|---|---|---|---|---|---|
| 13 | -0.05 | +0.24 | -0.17 | -0.13 | +0.05 | -0.05 | +1.02 |
| 10 | -0.05 | -0.02 | -0.15 | -0.04 | -0.00 | +0.17 | +0.97 |
| 7 | -0.03 | -0.07 | +0.06 | -0.11 | -0.05 | +0.06 | +1.05 |
| 5 | -0.03 | +0.14 | +0.10 | -0.12 | +0.06 | +0.05 | +0.95 |
| 3 | +0.01 | +0.30 | -0.02 | -0.07 | -0.06 | +0.16 | +0.93 |
| 2 | +0.07 | +0.16 | +0.11 | -0.11 | -0.07 | +0.11 | +0.93 |

**Verdict: FAIL.** Out-of-sample: 445 trades, return -9.9% after fees, t = -2.2, 2 of 6 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks, t >= 2.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | nothing profitable yet | 0 | +0.00 |
| 2026-W46 | 13 min left, model edge >= 0.02, buys no | 114 | +3.95 |
| 2026-W47 | 13 min left, model edge >= 0.02, buys no | 116 | -13.09 |
| 2026-W48 | 2 min left, model edge >= 0.01, buys yes | 116 | +1.48 |
| 2026-W49 | 2 min left, model edge >= 0.01, buys yes | 95 | -12.15 |
| 2026-W50 | 10 min left, model edge >= 0.03, buys both | 1 | -0.38 |
| 2026-W51 | 3 min left, model edge >= 0.01, buys yes | 3 | -0.30 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 3 min left, model edge >= 0.02, buys yes | 250 | +4.2% | 1.0 |
| 3 min left, model edge >= 0.03, buys yes | 132 | +6.0% | 0.9 |
| 3 min left, model edge >= 0.01, buys yes | 432 | +2.9% | 0.9 |
| 10 min left, model edge >= 0.03, buys both | 187 | +6.2% | 0.7 |
| 10 min left, model edge >= 0.03, buys no | 150 | +5.6% | 0.6 |
| 13 min left, model edge >= 0.01, buys both | 725 | +1.1% | 0.3 |
| 13 min left, model edge >= 0.01, buys no | 617 | +1.1% | 0.2 |
| 2 min left, model edge >= 0.02, buys no | 50 | +1.7% | 0.2 |


# KXSOL15M: learned model

5298 markets; spot = Coinbase; options volatility not available.

Accuracy on weeks the model never saw (log-loss, lower is better): model vs Kalshi's price

| minutes left | checks | model | Kalshi | model better by |
|---|---|---|---|---|
| 13 | 4066 | 0.6321 | 0.6320 | -0.0% |
| 10 | 4066 | 0.5610 | 0.5608 | -0.0% |
| 7 | 4066 | 0.4673 | 0.4674 | +0.0% |
| 5 | 4066 | 0.3893 | 0.3885 | -0.2% |
| 3 | 4066 | 0.2801 | 0.2801 | -0.0% |
| 2 | 4066 | 0.2149 | 0.2143 | -0.3% |

Latest learned weights (how much each input matters):

| minutes left | const | z_fast | z_slow | z_iv | mom1 | mom5 | kalshi |
|---|---|---|---|---|---|---|---|
| 13 | -0.06 | +0.13 | +0.04 | +0.04 | +0.04 | +0.01 | +0.79 |
| 10 | -0.07 | +0.39 | +0.02 | +0.02 | +0.02 | +0.11 | +0.65 |
| 7 | -0.05 | +0.68 | -0.03 | -0.03 | -0.01 | +0.04 | +0.65 |
| 5 | -0.05 | +0.56 | -0.03 | -0.03 | +0.03 | +0.04 | +0.74 |
| 3 | +0.01 | +0.36 | +0.02 | +0.02 | -0.07 | +0.15 | +0.79 |
| 2 | -0.00 | +0.39 | -0.00 | -0.00 | -0.02 | +0.07 | +0.79 |

**Verdict: FAIL.** Out-of-sample: 136 trades, return -2.4% after fees, t = -0.4, 2 of 5 weeks profitable. (Goal: >= 300 trades, >= +3%, >= 67% of weeks, t >= 2.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | nothing profitable yet | 0 | +0.00 |
| 2026-W46 | nothing profitable yet | 0 | +0.00 |
| 2026-W47 | 5 min left, model edge >= 0.02, buys no | 31 | -0.86 |
| 2026-W48 | 3 min left, model edge >= 0.01, buys no | 58 | +0.45 |
| 2026-W49 | 3 min left, model edge >= 0.02, buys no | 19 | -1.81 |
| 2026-W50 | 3 min left, model edge >= 0.01, buys no | 23 | +0.90 |
| 2026-W51 | 3 min left, model edge >= 0.01, buys no | 5 | -0.44 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 3 min left, model edge >= 0.01, buys no | 189 | +4.2% | 0.8 |
| 3 min left, model edge >= 0.01, buys both | 368 | +2.3% | 0.6 |
| 3 min left, model edge >= 0.02, buys no | 78 | +4.8% | 0.5 |
| 5 min left, model edge >= 0.03, buys no | 92 | +3.1% | 0.4 |
| 5 min left, model edge >= 0.02, buys no | 239 | +1.6% | 0.4 |
| 13 min left, model edge >= 0.01, buys both | 316 | +2.1% | 0.3 |
| 3 min left, model edge >= 0.03, buys both | 58 | +3.2% | 0.3 |
| 13 min left, model edge >= 0.01, buys no | 312 | +1.8% | 0.3 |
