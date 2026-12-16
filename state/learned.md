# What the bot has learned

Updated 2026-12-16T14:30:39+00:00

- graded 2038 forecasts over 91 settled city-days
- model RMSE 1.83F vs market RMSE 1.05F over 67 city-days -> model weight 0.248

## Forecast spread by hours left (1.00 = hand-set default)

| hours left | forecasts | scale |
|---|---|---|
| 0-6 | 375 | 0.804 |
| 6-12 | 384 | 1.0 |
| 12-24 | 585 | 0.945 |
| 24-48 | 694 | 0.684 |

## NWS bias by station (°F added to the NWS forecast)

| station | bias |
|---|---|
| KSDF | -1.47 |
| KMSY | +0.70 |
| KMSP | +0.60 |
| KHOU | +0.51 |
| KPHX | -0.49 |
| KDEN | +0.49 |
| KEWR | -0.48 |
| KSAT | +0.47 |
| KBOS | -0.47 |
| KDFW | +0.44 |
| KDCA | -0.37 |
| KMIA | -0.35 |
| KSFO | -0.33 |
| KMDW | -0.27 |
| KOKC | +0.24 |
| KPHL | -0.22 |
| KSAN | -0.17 |
| KTTN | -0.16 |
| KNYC | +0.14 |
| KATL | -0.03 |
| KAUS | -0.03 |
| KSEA | +0.02 |
| KLAX | +0.00 |
| KLAS | +0.00 |
