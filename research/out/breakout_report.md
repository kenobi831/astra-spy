# Opening-range breakout study (SPY underlying, net of $0.01/share/side)

Data: Alpaca SIP 1-minute bars 2021-06-01 to 2026-12-17. Development: 2021-06-01 to 2025-12-16 (1143 sessions). Holdout: 2025-12-17 to 2026-12-16 (253 sessions). Entry = open of the bar after confirmation (bar proxy). R = |entry - stop|. See docs/PREREGISTRATION.md.

## 1. Filters added one at a time (development period)

### OR5

| Variant | Trades | Win | Mean R | Median R | PF | Max DD (R) | Losing streak |
| --- | --- | --- | --- | --- | --- | --- | --- |
| plain breakout | 420 | 35% | -0.193 | -1.046 | 0.72 | 94.5 | 11 |
| plain + atr_band | 380 | 35% | -0.194 | -1.045 | 0.71 | 85.4 | 11 |
| plain + rvol | 120 | 34% | -0.203 | -1.040 | 0.70 | 30.1 | 14 |
| plain + body | 174 | 31% | -0.273 | -1.047 | 0.61 | 57.3 | 10 |
| plain + vwap | 420 | 35% | -0.193 | -1.046 | 0.72 | 94.5 | 11 |
| plain + level | 317 | 36% | -0.176 | -1.047 | 0.74 | 69.9 | 11 |
| full - atr_band | 35 | 23% | -0.462 | -1.046 | 0.41 | 18.5 | 8 |
| full - rvol | 114 | 32% | -0.234 | -1.045 | 0.66 | 32.7 | 9 |
| full - body | 94 | 35% | -0.186 | -1.040 | 0.72 | 23.1 | 10 |
| full - vwap | 34 | 24% | -0.446 | -1.046 | 0.43 | 17.5 | 8 |
| full - level | 40 | 22% | -0.462 | -1.046 | 0.41 | 20.8 | 10 |
| FULL | 34 | 24% | -0.446 | -1.046 | 0.43 | 17.5 | 8 |
| FULL + news strict | 21 | 33% | -0.202 | -1.032 | 0.70 | 7.1 | 5 |

### OR15

| Variant | Trades | Win | Mean R | Median R | PF | Max DD (R) | Losing streak |
| --- | --- | --- | --- | --- | --- | --- | --- |
| plain breakout | 562 | 41% | -0.033 | -0.530 | 0.94 | 47.0 | 9 |
| plain + atr_band | 516 | 41% | -0.034 | -0.565 | 0.94 | 41.5 | 9 |
| plain + rvol | 175 | 46% | +0.057 | -0.245 | 1.12 | 18.1 | 8 |
| plain + body | 209 | 42% | +0.010 | -0.245 | 1.02 | 21.0 | 7 |
| plain + vwap | 562 | 41% | -0.033 | -0.530 | 0.94 | 47.0 | 9 |
| plain + level | 421 | 40% | -0.050 | -0.599 | 0.91 | 42.6 | 8 |
| full - atr_band | 59 | 46% | +0.078 | -0.303 | 1.17 | 9.8 | 7 |
| full - rvol | 145 | 41% | +0.005 | -0.303 | 1.01 | 13.1 | 6 |
| full - body | 113 | 42% | +0.016 | -0.455 | 1.03 | 16.5 | 13 |
| full - vwap | 49 | 45% | +0.075 | -0.303 | 1.16 | 8.8 | 6 |
| full - level | 56 | 45% | +0.076 | -0.319 | 1.16 | 8.8 | 6 |
| FULL | 49 | 45% | +0.075 | -0.303 | 1.16 | 8.8 | 6 |
| FULL + news strict | 7 | 0% | -0.653 | -1.033 | 0.00 | 4.6 | 7 |

### OR30

| Variant | Trades | Win | Mean R | Median R | PF | Max DD (R) | Losing streak |
| --- | --- | --- | --- | --- | --- | --- | --- |
| plain breakout | 506 | 40% | -0.060 | -0.223 | 0.87 | 40.8 | 12 |
| plain + atr_band | 400 | 41% | -0.058 | -0.223 | 0.88 | 30.0 | 11 |
| plain + rvol | 170 | 38% | -0.049 | -0.154 | 0.88 | 17.6 | 8 |
| plain + body | 233 | 39% | -0.045 | -0.160 | 0.89 | 13.7 | 12 |
| plain + vwap | 506 | 40% | -0.060 | -0.223 | 0.87 | 40.8 | 12 |
| plain + level | 380 | 39% | -0.068 | -0.238 | 0.85 | 36.9 | 11 |
| full - atr_band | 80 | 32% | -0.119 | -0.205 | 0.72 | 11.3 | 5 |
| full - rvol | 121 | 49% | +0.094 | -0.022 | 1.26 | 4.2 | 4 |
| full - body | 77 | 49% | +0.118 | -0.000 | 1.31 | 8.9 | 7 |
| full - vwap | 33 | 52% | +0.116 | +0.007 | 1.32 | 3.4 | 4 |
| full - level | 36 | 50% | +0.096 | -0.004 | 1.27 | 3.4 | 4 |
| FULL | 33 | 52% | +0.116 | +0.007 | 1.32 | 3.4 | 4 |
| FULL + news strict | 11 | 55% | +0.245 | +0.144 | 1.77 | 2.1 | 2 |

## 2. Development vs untouched holdout

| Variant | Period | Trades | Win | Mean R | Median R | PF | Max DD (R) | Losing streak | Boot 95% (mean R) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OR15 FULL (primary) | dev  49 | 45% | +0.075 | -0.303 | 1.16 | 8.8 | 6 | -0.228 to +0.391 |
| OR15 FULL (primary) | holdout  5 | 40% | -0.074 | -1.011 | 0.88 | 2.1 | 2 | -1.029 to +1.237 |
| OR5 FULL | dev  34 | 24% | -0.446 | -1.046 | 0.43 | 17.5 | 8 | -0.790 to -0.057 |
| OR5 FULL | holdout  12 | 25% | -0.335 | -1.025 | 0.52 | 5.5 | 5 | -0.852 to +0.310 |
| OR30 FULL | dev  33 | 52% | +0.116 | +0.007 | 1.32 | 3.4 | 4 | -0.223 to +0.467 |
| OR30 FULL | holdout  3 | 33% | -0.261 | -0.256 | 0.39 | 1.3 | 2 | +nan to +nan |
| OR15 FULL + news strict | dev  7 | 0% | -0.653 | -1.033 | 0.00 | 4.6 | 7 | -1.043 to -0.290 |
| OR15 FULL + news strict | holdout  1 | 100% | +1.467 | +1.467 | inf | 0.0 | 0 | +nan to +nan |

## 3. Rolling 6-month validation windows (OR15 FULL; nothing is fitted)

| Validation window | Trades | Win | Mean R |
| --- | --- | --- | --- |
| 2023-07-01 to 2023-12-31 | 8 | 12% | -0.752 |
| 2024-01-01 to 2024-06-30 | 5 | 40% | -0.017 |
| 2024-07-01 to 2024-12-31 | 3 | 33% | -0.704 |
| 2025-01-01 to 2025-06-30 | 7 | 71% | +0.749 |
| 2025-07-01 to 2025-12-16 | 2 | 0% | -0.737 |
| 2025-12-17 to 2026-06-30 (holdout) | 3 | 33% | -0.198 |
| 2026-07-01 to 2026-12-16 (holdout) | 2 | 50% | +0.113 |

## 4. Stress tests, OR15 FULL, development period

| Variant | Trades | Win | Mean R | Median R | PF | Max DD (R) | Losing streak |
| --- | --- | --- | --- | --- | --- | --- | --- |
| baseline | 49 | 45% | +0.075 | -0.303 | 1.16 | 8.8 | 6 |
| double costs ($0.02/side) | 49 | 43% | +0.027 | -0.338 | 1.06 | 9.8 | 6 |
| 60-second entry delay | 31 | 52% | +0.159 | +0.030 | 1.38 | 2.7 | 3 |
| ATR band 0.08-0.50 | 52 | 42% | +0.011 | -0.372 | 1.02 | 9.8 | 7 |
| ATR band 0.12-0.40 | 40 | 48% | +0.128 | -0.045 | 1.28 | 8.2 | 5 |
| RVOL >= 1.10 | 67 | 45% | +0.071 | -0.183 | 1.16 | 12.5 | 7 |
| RVOL >= 1.30 | 34 | 35% | -0.123 | -0.704 | 0.78 | 9.1 | 6 |
| body >= 0.40 | 52 | 42% | +0.011 | -0.372 | 1.02 | 10.0 | 7 |
| body >= 0.60 | 41 | 41% | +0.019 | -0.336 | 1.04 | 7.9 | 5 |
| buffer 0.04W | 49 | 47% | +0.080 | -0.303 | 1.17 | 6.3 | 5 |
| buffer 0.06W | 52 | 46% | +0.096 | -0.342 | 1.21 | 8.2 | 6 |
| target 1.25R | 49 | 49% | +0.075 | -0.025 | 1.18 | 8.5 | 6 |
| target 1.75R | 49 | 43% | +0.111 | -0.336 | 1.23 | 9.4 | 6 |
| stop 0.10W | 50 | 48% | +0.143 | -0.054 | 1.31 | 9.8 | 6 |
| stop 0.20W | 46 | 50% | +0.090 | -0.027 | 1.22 | 4.9 | 3 |
| remove 5 best trades | 44 | - | -0.083 | - | - | - | - |

## 5. OR15 FULL: where sessions drop out (dev + holdout)

| Status | Sessions |
| --- | --- |
| skip:rvol | 937 |
| skip:body | 168 |
| skip:atr_band | 91 |
| trade | 54 |
| skip:failed_confirmation | 50 |
| skip:no_breakout | 30 |
| skip:no_atr_history | 23 |
| skip:close_location | 14 |
| skip:feed_or_shortened | 14 |
| skip:level_too_close | 7 |
| skip:no_rvol_history | 5 |
| skip:entry_check | 2 |
| skip:after_1030 | 1 |

Exit reasons: stop 21, target 19, early_no_progress 10, time 4. Sides: {'short': 28, 'long': 26}. Mean MFE 0.97R, mean MAE 0.48R, mean hold 7.3 min.

## 6. Research hurdles, primary variant (OR15 FULL)

| Hurdle | Required | Result | Pass |
| --- | --- | --- | --- |
| Out-of-sample trades | >= 200 | 5 holdout (49 development) | no |
| Net profit factor (development) | >= 1.25 | 1.16 | no |
| Lower 95% bootstrap bound, mean net R | > 0 | -0.228 | no |
| Holdout mean net R | > 0 | -0.074 (n=5) | no |
| Stressed expectancy (2x cost + 60 s delay) | > 0 | +0.114 | yes |
