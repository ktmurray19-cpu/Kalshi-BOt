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

`.github/workflows/bot.yml` runs `bot.py` every 30 minutes and commits `state/`.
`.github/workflows/review.yml` scores the forecasts every 6 hours into `state/review.md`.

- **Paper mode (default):** prices real markets, simulates fills at the ask, and tracks a
  $20 paper ledger in `state/ledger_paper.json`.
- **Live mode:** add the repository **variable** `LIVE_TRADING` = `true`
  (Settings > Secrets and variables > Actions > Variables). Needs these secrets:
  - `KALSHI_KEY_ID`
  - `KALSHI_PRIVATE_KEY` (the whole PEM file, including the BEGIN/END lines)

  Live mode uses `state/ledger_live.json`, which starts fresh at $20.
- **Sprint end:** the variable `SPRINT_END_UTC` (e.g. `2026-12-15T18:00:00Z`) stops new
  trades after that time. Open positions still settle and get scored.

To stop it, delete the `LIVE_TRADING` variable (back to paper), or disable the workflow
under Actions.

## How to tell if it works

The ledger balance after 48 hours is mostly luck: too few trades. The real test is
`state/review.md`, which compares the bot's probability with Kalshi's price on **every**
market it priced (logged once each in `state/predictions.csv`), once they settle.

- **Brier score:** the average squared error of a forecast; lower is better. If the
  model's score beats the market's over 100+ markets, there is an edge worth scaling.
- **Temperature calibration:** whether the assumed forecast error (sigma) matches reality.
  If the spread is above 1, the model is overconfident and sees edges that are not there.

## Files

- `state/trades.csv`: every order, with the model's probability, edge and inputs
- `state/predictions.csv`: the model vs the price for every market, logged once each
- `state/review.md`: the scorecard

## Sports (practice mode)

`sports.py` never places real orders. Three times a day it pulls moneyline odds from sharp
books (Pinnacle, then Betfair's exchange) through The Odds API, removes the bookmaker margin
to get fair win probabilities, and compares them with Kalshi's NFL, NBA, NHL and college
basketball game markets.

- Needs the secret `ODDS_API_KEY` (free key from the-odds-api.com; about 360 of the 500
  free monthly credits used).
- Paper-buys when Kalshi's ask is 3+ cents under fair after fees, with the same Kelly and
  dollar limits as weather, in `state/ledger_sports_paper.json`.
- Logs every comparison to `state/sports_predictions.csv`; `review.py` scores sharp odds
  vs Kalshi prices once games settle.
- To fetch odds right away: Actions > weather-bot > Run workflow > tick "force_odds".
