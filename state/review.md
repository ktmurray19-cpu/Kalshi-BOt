# Bot review (2026-12-14 14:31 UTC)

**ledger_live.json**: equity $23.19 (start $20.00)
- open: 1 positions, $1.16 at risk
- closed: 8 trades, won 3, realised P&L $+3.19

**ledger_paper.json**: equity $20.00 (start $20.00)
- open: 5 positions, $9.99 at risk

## Forecast accuracy: 156 settled of 330 predicted markets
- model Brier score:  0.1177
- market Brier score: 0.0718
- verdict: model is LESS accurate than the market (-63.9%)
- big disagreements (10+ points): 86, model closer on 17

## Temperature model over 26 settled city-days
- bias (actual - forecast): -1.15F
- error spread vs assumed sigma: 0.74 (1.00 = right, >1 = overconfident)
- within 1 sigma: 73% (calibrated = ~68%)

## Sports (practice)
**ledger_sports_paper.json**: equity $20.00 (start $20.00)
- open: 0 positions, $0.00 at risk
- 74 settled of 84 priced team-markets
- sharp-book Brier 0.2075 vs Kalshi Brier 0.2061
- average gap between sharp odds and Kalshi: 0.8 points (Kalshi's fee is ~1.75 points at 50 cents)
