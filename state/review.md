# Bot review (2026-12-16 08:42 UTC)

**ledger_live.json**: equity $22.03 (start $20.00)
- open: 0 positions, $0.00 at risk
- closed: 9 trades, won 3, realised P&L $+2.03

**ledger_paper.json**: equity $20.00 (start $20.00)
- open: 5 positions, $9.99 at risk

## Forecast accuracy: 330 settled of 474 predicted markets
- model Brier score:  0.1212
- market Brier score: 0.0751
- verdict: model is LESS accurate than the market (-61.4%)
- big disagreements (10+ points): 183, model closer on 34

## Temperature model over 55 settled city-days
- bias (actual - forecast): -1.05F
- error spread vs assumed sigma: 0.68 (1.00 = right, >1 = overconfident)
- within 1 sigma: 82% (calibrated = ~68%)

## Sports (practice)
**ledger_sports_paper.json**: equity $20.00 (start $20.00)
- open: 2 positions, $0.87 at risk
- 186 settled of 226 priced team-markets
- sharp-book Brier 0.2053 vs Kalshi Brier 0.1944
- average gap between sharp odds and Kalshi: 2.6 points (Kalshi's fee is ~1.75 points at 50 cents)
