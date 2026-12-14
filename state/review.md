# Bot review (2026-12-14 21:01 UTC)

**ledger_live.json**: equity $22.03 (start $20.00)
- open: 0 positions, $0.00 at risk
- closed: 9 trades, won 3, realised P&L $+2.03

**ledger_paper.json**: equity $20.00 (start $20.00)
- open: 5 positions, $9.99 at risk

## Forecast accuracy: 186 settled of 474 predicted markets
- model Brier score:  0.1184
- market Brier score: 0.0737
- verdict: model is LESS accurate than the market (-60.7%)
- big disagreements (10+ points): 101, model closer on 20

## Temperature model over 31 settled city-days
- bias (actual - forecast): -1.22F
- error spread vs assumed sigma: 0.70 (1.00 = right, >1 = overconfident)
- within 1 sigma: 74% (calibrated = ~68%)

## Sports (practice)
**ledger_sports_paper.json**: equity $20.00 (start $20.00)
- open: 2 positions, $0.87 at risk
- 74 settled of 136 priced team-markets
- sharp-book Brier 0.2075 vs Kalshi Brier 0.2061
- average gap between sharp odds and Kalshi: 1.0 points (Kalshi's fee is ~1.75 points at 50 cents)
