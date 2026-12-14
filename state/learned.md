# What the bot has learned

Updated 2026-12-14T18:00:34+00:00

- graded 357 forecasts over 48 settled city-days
- model RMSE 1.41F vs market RMSE 0.90F over 24 city-days -> model weight 0.289

## Forecast spread by hours left (1.00 = hand-set default)

| hours left | forecasts | scale |
|---|---|---|
| 0-6 | 296 | 0.753 |
| 6-12 | 61 | 1.08 |
| 12-24 | 0 | 1.0 |
| 24-48 | 0 | 1.0 |

## NWS bias by station (°F added to the NWS forecast)

| station | bias |
|---|---|
