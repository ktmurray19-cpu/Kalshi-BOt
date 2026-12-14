# KXBTCD: hourly above/below, minute resolution

1407 hourly events with minute-level books; BTC-USD 1-minute prices from Coinbase.
Accuracy on strikes in play (Brier, lower is better): formula vs Kalshi mid

| minutes before expiry | strike-checks | formula | Kalshi |
|---|---|---|---|
| 5 | 34 | 0.0003 | 0.0183 |
| 10 | 34 | 0.0020 | 0.0183 |
| 15 | 27 | 0.0124 | 0.0033 |
| 20 | 19455 | 0.0614 | 0.0815 |
| 30 | 22328 | 0.0750 | 0.0760 |
| 40 | 22902 | 0.0851 | 0.0817 |
| 50 | 23412 | 0.0945 | 0.0909 |

**Verdict: PASS.** Out-of-sample: 650 trades, return +59.8% after fees, t = 17.7, 7 of 7 months profitable. (Goal: >= 300 trades, >= +3%, >= 67% of months.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | 20 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.03, buys both | 149 | +37.74 |
| 2026-W46 | 20 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.03, buys both | 140 | +27.23 |
| 2026-W47 | 20 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.08, buys both | 102 | +33.41 |
| 2026-W48 | 20 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.08, buys both | 96 | +32.12 |
| 2026-W49 | 20 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.08, buys both | 77 | +29.41 |
| 2026-W50 | 20 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.08, buys both | 84 | +30.28 |
| 2026-W51 | 20 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.08, buys both | 2 | +1.09 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 20 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.08, buys both | 765 | +70.9% | 21.0 |
| 20 min before expiry, volatility from last 60 min x1.0, formula weight 0.5, min edge 0.08, buys both | 645 | +95.5% | 20.6 |
| 20 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.03, buys both | 1203 | +44.5% | 20.3 |
| 20 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.02, buys both | 1267 | +41.6% | 20.0 |
| 20 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.05, buys both | 1022 | +52.1% | 19.8 |
| 20 min before expiry, volatility from last 60 min x1.0, formula weight 0.5, min edge 0.05, buys both | 852 | +73.5% | 19.8 |
| 20 min before expiry, volatility from last 60 min x0.8, formula weight 0.75, min edge 0.02, buys both | 1300 | +34.2% | 19.0 |
| 20 min before expiry, volatility from last 60 min x0.8, formula weight 0.75, min edge 0.03, buys both | 1282 | +34.7% | 19.0 |

# KXETHD: hourly above/below, minute resolution

1406 hourly events with minute-level books; ETH-USD 1-minute prices from Coinbase.
Accuracy on strikes in play (Brier, lower is better): formula vs Kalshi mid

| minutes before expiry | strike-checks | formula | Kalshi |
|---|---|---|---|
| 5 | 121 | 0.0184 | 0.0163 |
| 10 | 121 | 0.0453 | 0.0385 |
| 15 | 121 | 0.0548 | 0.0472 |
| 20 | 121 | 0.0576 | 0.0533 |
| 30 | 41123 | 0.0274 | 0.0416 |
| 40 | 61234 | 0.0215 | 0.0320 |
| 50 | 67770 | 0.0219 | 0.0319 |

**Verdict: PASS.** Out-of-sample: 519 trades, return +47.8% after fees, t = 11.5, 7 of 7 months profitable. (Goal: >= 300 trades, >= +3%, >= 67% of months.)

| test period | settings chosen from earlier periods only | trades | P&L |
|---|---|---|---|
| 2026-W45 | 30 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.08, buys both | 67 | +17.54 |
| 2026-W46 | 30 min before expiry, volatility from last 360 min x0.8, formula weight 0.5, min edge 0.08, buys both | 70 | +24.02 |
| 2026-W47 | 30 min before expiry, volatility from last 360 min x0.8, formula weight 0.5, min edge 0.08, buys both | 76 | +14.95 |
| 2026-W48 | 30 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.05, buys both | 95 | +22.73 |
| 2026-W49 | 30 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.05, buys both | 109 | +16.36 |
| 2026-W50 | 30 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.05, buys both | 101 | +20.94 |
| 2026-W51 | 30 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.08, buys both | 1 | +0.52 |

Best settings over the whole period (in-sample, reference only):

| settings | trades | return | t |
|---|---|---|---|
| 30 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.08, buys both | 584 | +64.0% | 15.3 |
| 30 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.05, buys both | 879 | +44.4% | 15.1 |
| 30 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.03, buys both | 1114 | +35.0% | 14.8 |
| 30 min before expiry, volatility from last 60 min x0.8, formula weight 0.5, min edge 0.02, buys both | 1227 | +31.8% | 14.8 |
| 30 min before expiry, volatility from last 60 min x0.8, formula weight 0.75, min edge 0.02, buys both | 1321 | +28.1% | 14.8 |
| 30 min before expiry, volatility from last 60 min x0.8, formula weight 0.75, min edge 0.08, buys both | 915 | +39.5% | 14.7 |
| 30 min before expiry, volatility from last 60 min x0.8, formula weight 0.75, min edge 0.05, buys both | 1146 | +31.9% | 14.5 |
| 30 min before expiry, volatility from last 60 min x0.8, formula weight 0.75, min edge 0.03, buys both | 1273 | +28.9% | 14.4 |
