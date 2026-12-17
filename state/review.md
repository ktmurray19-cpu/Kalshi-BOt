# Bot review (2026-12-17 22:15 UTC)

**ledger_live.json**: equity $22.03 (start $20.00)
- open: 0 positions, $0.00 at risk
- closed: 9 trades, won 3, realised P&L $+2.03

**ledger_paper.json**: equity $20.00 (start $20.00)
- open: 5 positions, $9.99 at risk

## Forecast accuracy: 474 settled of 474 predicted markets
- model Brier score:  0.1239
- market Brier score: 0.0761
- verdict: model is LESS accurate than the market (-62.7%)
- big disagreements (10+ points): 266, model closer on 51

## Temperature model over 79 settled city-days
- bias (actual - forecast): -0.75F
- error spread vs assumed sigma: 0.68 (1.00 = right, >1 = overconfident)
- within 1 sigma: 85% (calibrated = ~68%)

## Sports (practice)
**ledger_sports_paper.json**: equity $20.00 (start $20.00)
- open: 4 positions, $1.70 at risk
- 276 settled of 360 priced team-markets
- sharp-book Brier 0.1856 vs Kalshi Brier 0.1772
- average gap between sharp odds and Kalshi: 2.3 points (Kalshi's fee is ~1.75 points at 50 cents)
