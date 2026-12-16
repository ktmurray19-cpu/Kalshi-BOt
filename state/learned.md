# What the bot has learned

Updated 2026-12-16T07:00:53+00:00

- graded 1701 forecasts over 72 settled city-days
- model RMSE 1.78F vs market RMSE 1.04F over 48 city-days -> model weight 0.253

## Forecast spread by hours left (1.00 = hand-set default)

| hours left | forecasts | scale |
|---|---|---|
| 0-6 | 375 | 0.804 |
| 6-12 | 384 | 1.0 |
| 12-24 | 585 | 0.945 |
| 24-48 | 357 | 0.74 |

## NWS bias by station (°F added to the NWS forecast)

| station | bias |
|---|---|
| KSDF | -1.39 |
| KBOS | -0.50 |
| KMSP | +0.40 |
| KPHX | -0.40 |
| KSFO | -0.33 |
| KDCA | -0.27 |
| KEWR | -0.25 |
| KSAT | +0.24 |
| KDFW | +0.18 |
| KATL | -0.17 |
| KSAN | -0.17 |
| KPHL | -0.17 |
| KNYC | +0.17 |
| KMSY | +0.17 |
| KMDW | -0.15 |
| KTTN | -0.10 |
| KDEN | -0.10 |
| KHOU | +0.09 |
| KOKC | +0.09 |
| KAUS | -0.03 |
| KSEA | +0.02 |
| KMIA | +0.00 |
| KLAX | +0.00 |
| KLAS | +0.00 |
