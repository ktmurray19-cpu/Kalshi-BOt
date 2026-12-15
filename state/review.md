# Bot review (2026-12-15 14:10 UTC)

**ledger_live.json**: equity $22.03 (start $20.00)
- open: 0 positions, $0.00 at risk
- closed: 9 trades, won 3, realised P&L $+2.03

**ledger_paper.json**: equity $20.00 (start $20.00)
- open: 5 positions, $9.99 at risk

## Forecast accuracy: 300 settled of 474 predicted markets
- model Brier score:  0.1209
- market Brier score: 0.0757
- verdict: model is LESS accurate than the market (-59.8%)
- big disagreements (10+ points): 167, model closer on 31

## Temperature model over 50 settled city-days
- bias (actual - forecast): -1.12F
- error spread vs assumed sigma: 0.71 (1.00 = right, >1 = overconfident)
- within 1 sigma: 80% (calibrated = ~68%)

## Sports (practice)
**ledger_sports_paper.json**: equity $20.00 (start $20.00)
- open: 2 positions, $0.87 at risk
- 116 settled of 164 priced team-markets
- sharp-book Brier 0.2161 vs Kalshi Brier 0.2161
- average gap between sharp odds and Kalshi: 4.3 points (Kalshi's fee is ~1.75 points at 50 cents)
