# What the bot has learned

Updated 2026-12-15T14:00:38+00:00

- graded 1253 forecasts over 64 settled city-days
- model RMSE 1.87F vs market RMSE 1.04F over 40 city-days -> model weight 0.235

## Forecast spread by hours left (1.00 = hand-set default)

| hours left | forecasts | scale |
|---|---|---|
| 0-6 | 368 | 0.805 |
| 6-12 | 277 | 1.085 |
| 12-24 | 392 | 1.095 |
| 24-48 | 216 | 0.857 |

## NWS bias by station (°F added to the NWS forecast)

| station | bias |
|---|---|
| KSDF | -1.39 |
| KBOS | -0.50 |
| KMSP | +0.40 |
| KDCA | -0.27 |
| KEWR | -0.25 |
| KSAT | +0.24 |
| KDFW | +0.18 |
| KATL | -0.17 |
| KPHL | -0.17 |
| KNYC | +0.17 |
| KMSY | +0.17 |
| KMDW | -0.15 |
| KHOU | +0.09 |
| KOKC | +0.09 |
| KAUS | -0.03 |
| KMIA | +0.00 |
