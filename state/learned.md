# What the bot has learned

Updated 2026-12-16T14:00:38+00:00

- graded 2008 forecasts over 89 settled city-days
- model RMSE 1.79F vs market RMSE 1.06F over 65 city-days -> model weight 0.259

## Forecast spread by hours left (1.00 = hand-set default)

| hours left | forecasts | scale |
|---|---|---|
| 0-6 | 375 | 0.804 |
| 6-12 | 384 | 1.0 |
| 12-24 | 585 | 0.945 |
| 24-48 | 664 | 0.671 |

## NWS bias by station (°F added to the NWS forecast)

| station | bias |
|---|---|
| KSDF | -1.47 |
| KMSY | +0.70 |
| KMSP | +0.60 |
| KHOU | +0.51 |
| KEWR | -0.48 |
| KSAT | +0.47 |
| KBOS | -0.47 |
| KDFW | +0.44 |
| KPHX | -0.40 |
| KDCA | -0.37 |
| KMIA | -0.35 |
| KSFO | -0.33 |
| KMDW | -0.27 |
| KOKC | +0.24 |
| KPHL | -0.22 |
| KSAN | -0.17 |
| KTTN | -0.16 |
| KNYC | +0.14 |
| KDEN | -0.10 |
| KATL | -0.03 |
| KAUS | -0.03 |
| KSEA | +0.02 |
| KLAX | +0.00 |
| KLAS | +0.00 |
