# What the bot has learned

Updated 2026-12-15T14:30:32+00:00

- graded 1421 forecasts over 67 settled city-days
- model RMSE 1.85F vs market RMSE 1.04F over 43 city-days -> model weight 0.242

## Forecast spread by hours left (1.00 = hand-set default)

| hours left | forecasts | scale |
|---|---|---|
| 0-6 | 375 | 0.804 |
| 6-12 | 319 | 1.045 |
| 12-24 | 465 | 1.034 |
| 24-48 | 262 | 0.828 |

## NWS bias by station (°F added to the NWS forecast)

| station | bias |
|---|---|
| KSDF | -1.39 |
| KBOS | -0.50 |
| KMSP | +0.40 |
| KPHX | -0.40 |
| KDCA | -0.27 |
| KEWR | -0.25 |
| KSAT | +0.24 |
| KDFW | +0.18 |
| KATL | -0.17 |
| KPHL | -0.17 |
| KNYC | +0.17 |
| KMSY | +0.17 |
| KMDW | -0.15 |
| KTTN | -0.10 |
| KDEN | -0.10 |
| KHOU | +0.09 |
| KOKC | +0.09 |
| KAUS | -0.03 |
| KMIA | +0.00 |
