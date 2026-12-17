# What the bot has learned

Updated 2026-12-17T06:00:39+00:00

- graded 2103 forecasts over 96 settled city-days
- model RMSE 1.81F vs market RMSE 1.04F over 72 city-days -> model weight 0.248

## Forecast spread by hours left (1.00 = hand-set default)

| hours left | forecasts | scale |
|---|---|---|
| 0-6 | 375 | 0.804 |
| 6-12 | 384 | 1.0 |
| 12-24 | 585 | 0.945 |
| 24-48 | 759 | 0.669 |

## NWS bias by station (°F added to the NWS forecast)

| station | bias |
|---|---|
| KSDF | -1.47 |
| KMSY | +0.70 |
| KMSP | +0.60 |
| KSFO | -0.57 |
| KHOU | +0.51 |
| KPHX | -0.49 |
| KDEN | +0.49 |
| KEWR | -0.48 |
| KSAT | +0.47 |
| KBOS | -0.47 |
| KDFW | +0.44 |
| KSAN | -0.43 |
| KDCA | -0.37 |
| KMIA | -0.35 |
| KMDW | -0.27 |
| KOKC | +0.24 |
| KPHL | -0.22 |
| KTTN | -0.16 |
| KSEA | +0.15 |
| KLAX | +0.14 |
| KNYC | +0.14 |
| KLAS | +0.14 |
| KATL | -0.03 |
| KAUS | -0.03 |
