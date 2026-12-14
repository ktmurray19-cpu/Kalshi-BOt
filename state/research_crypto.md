# KXBTCD: crypto above/below

1407 settled Kalshi events, 9 weeks, BTC-USD 5-minute prices from Coinbase.
Fair value = chance the price ends above the strike, from current price and last-7-day volatility.
One trade per event (the biggest edge). Each week is traded with settings chosen on earlier weeks.

**Verdict: FAIL.** Out-of-sample: 6 trades, return -100.0% after fees, t = -17.5, 0 of 1 months profitable. (Goal: >= 300 trades, >= +3%, >= 67% of months.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | nothing profitable yet | 0 | +0.00 |
| 2026-W46 | nothing profitable yet | 0 | +0.00 |
| 2026-W47 | nothing profitable yet | 0 | +0.00 |
| 2026-W48 | nothing profitable yet | 0 | +0.00 |
| 2026-W49 | nothing profitable yet | 0 | +0.00 |
| 2026-W50 | 1h before expiry, volatility x0.8, formula weight 0.75, min edge 0.02, buys both | 6 | -0.92 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 1h before expiry, volatility x1.5, formula weight 1.0, min edge 0.02, buys both | 51 | +39.0% | 1.3 |
| 1h before expiry, volatility x1.5, formula weight 1.0, min edge 0.04, buys both | 51 | +39.0% | 1.3 |
| 1h before expiry, volatility x1.5, formula weight 0.5, min edge 0.02, buys both | 50 | +53.8% | 1.3 |
| 1h before expiry, volatility x1.25, formula weight 0.5, min edge 0.02, buys both | 50 | +42.3% | 1.3 |
| 1h before expiry, volatility x1.5, formula weight 1.0, min edge 0.07, buys both | 50 | +39.2% | 1.2 |
| 1h before expiry, volatility x1.5, formula weight 0.75, min edge 0.02, buys both | 51 | +38.2% | 1.2 |
| 1h before expiry, volatility x1.5, formula weight 0.75, min edge 0.04, buys both | 50 | +42.6% | 1.1 |
| 1h before expiry, volatility x0.8, formula weight 1.0, min edge 0.02, buys both | 50 | +18.8% | 1.1 |

# KXETHD: crypto above/below

1406 settled Kalshi events, 9 weeks, ETH-USD 5-minute prices from Coinbase.
Fair value = chance the price ends above the strike, from current price and last-7-day volatility.
One trade per event (the biggest edge). Each week is traded with settings chosen on earlier weeks.

**Verdict: FAIL.** Out-of-sample: 5 trades, return -18.5% after fees, t = -0.6, 0 of 1 months profitable. (Goal: >= 300 trades, >= +3%, >= 67% of months.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | nothing profitable yet | 0 | +0.00 |
| 2026-W46 | nothing profitable yet | 0 | +0.00 |
| 2026-W47 | nothing profitable yet | 0 | +0.00 |
| 2026-W48 | nothing profitable yet | 0 | +0.00 |
| 2026-W49 | nothing profitable yet | 0 | +0.00 |
| 2026-W50 | 20h before expiry, volatility x0.8, formula weight 1.0, min edge 0.02, buys both | 5 | -0.23 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 6h before expiry, volatility x1.5, formula weight 0.75, min edge 0.02, buys both | 50 | -12.0% | -0.5 |
| 20h before expiry, volatility x1.5, formula weight 0.75, min edge 0.02, buys both | 50 | -15.1% | -0.5 |
| 20h before expiry, volatility x1.5, formula weight 1.0, min edge 0.02, buys both | 51 | -14.3% | -0.6 |
| 6h before expiry, volatility x1.5, formula weight 1.0, min edge 0.02, buys both | 51 | -21.7% | -0.9 |
| 20h before expiry, volatility x1.5, formula weight 1.0, min edge 0.02, buys yes | 51 | -49.7% | -2.7 |
