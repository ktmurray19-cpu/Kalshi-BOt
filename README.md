# Kalshi weather bot

Trades Kalshi's daily high-temperature markets (US cities, deg F) with fixed rules.
No discretion: every number lives in `config.py`.

## The formula

For each city/day market closing within 36 hours:

1. **Forecast the high.** `mu` = the larger of the NWS daytime-period high and the max of
   the remaining NWS hourly forecast. On the day itself, `mu` is at least the highest
   reading so far + 1 deg F, and anything below that reading is impossible.
2. **Uncertainty.** `sigma = 1.5 + 0.05 * hours left in the day`, clamped to 1.2-4.5 deg F.
3. **Probability.** Normal(mu, sigma), rounded to whole degrees, summed over each bracket.
4. **Edge.** `q - price - fee`, where fee = `0.07 * P * (1 - P)` per contract (Kalshi's
   formula, rounded up to the cent). Checks both YES and NO. Needs >= 5 cents.
5. **Size.** Quarter Kelly: `0.25 * (q - c) / (1 - c) * equity`.
6. **Limits.**
   - $4 max per city/day, one entry per city/day, never added to
   - At most 50% of equity open at once
   - Prices between 5 and 95 cents only
   - Skips a city/day if the model and the market disagree by more than 5 deg F
     (usually a data problem, not an opportunity)
7. **Halt.** The bot only counts $20, whatever the account holds. If its own equity
   drops below $10, it stops for good until a person resets `state/ledger_*.json`.

## Running

GitHub Actions runs `bot.py` (`.github/workflows/bot.yml`), then commits `state/`. The 30-minute schedule is commented out for now; use the "Run workflow" button on the Actions tab, or uncomment the schedule to automate it.

- **Paper mode (default):** prices real markets, simulates fills at the ask, and tracks a
  $20 paper ledger in `state/ledger_paper.json`. Needs no API key.
- **Live mode:** add the repository **variable** `LIVE_TRADING` = `true`
  (Settings > Secrets and variables > Actions > Variables). Needs these secrets:
  - `KALSHI_KEY_ID`
  - `KALSHI_PRIVATE_KEY` (the whole PEM file, including the BEGIN/END lines)

  Live mode uses `state/ledger_live.json`, which starts fresh at $20.

To stop it, delete the `LIVE_TRADING` variable (back to paper), or disable the workflow
under Actions.

## Files

- `state/trades.csv`: every order, with the model's probability, edge and inputs
- `state/snapshots.csv`: once a day at 15:00 UTC, the model vs the price on every market
- `review.py`: P&L, and whether `sigma` is calibrated against actual settled highs
