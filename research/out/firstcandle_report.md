# Frozen first-candle rules on 5.5 years of SPY 1-minute bars

Data: Alpaca SIP 1-minute bars, raw prices, 2021-06-02 to 2026-12-17. Sessions evaluated: 1396; status counts: {'scored': 1363, 'flat': 28, 'no_print': 2, 'prior_incomplete': 2, 'skip': 1}. Print = close of the latest 1-minute bar starting 09:10-09:20 ET; first candle = 09:30 bar open to 09:34 bar close; grade in integer cents, +/-2c flat. No brief history, so M uses the gap sign.

## Whole period

| Cut | Result |
| --- | --- |
| All calls | 676-687 (49.6%, CI 47-52%), mean signed -0.020, sum -27.67, n=1363 |
| A, B, C only (M abstains) | 430-351 (55.1%, CI 52-59%), mean signed +0.047, sum +36.36, n=781 |
| Setup A | 204-168 (54.8%, CI 50-60%), mean signed +0.031, sum +11.66, n=372 |
| Setup B | 136-115 (54.2%, CI 48-60%), mean signed -0.010, sum -2.55, n=251 |
| Setup C | 90-68 (57.0%, CI 49-64%), mean signed +0.172, sum +27.25, n=158 |
| Setup M | 246-336 (42.3%, CI 38-46%), mean signed -0.110, sum -64.03, n=582 |
| Always GREEN | 52.2% of non-flat first candles were green (n=1363) |
| Gap sign | 48.0% (n=1363) |

## By year

| Year | All calls | A/B/C only | Always GREEN |
| --- | --- | --- | --- |
| 2021 | 71-74 (49.0%, CI 41-57%), mean signed -0.002, sum -0.29, n=145 | 42-32 (56.8%, CI 45-67%), mean signed +0.073, sum +5.37, n=74 | 49% |
| 2022 | 115-128 (47.3%, CI 41-54%), mean signed -0.119, sum -28.87, n=243 | 74-74 (50.0%, CI 42-58%), mean signed -0.116, sum -17.14, n=148 | 48% |
| 2023 | 119-128 (48.2%, CI 42-54%), mean signed -0.031, sum -7.58, n=247 | 74-63 (54.0%, CI 46-62%), mean signed +0.020, sum +2.72, n=137 | 60% |
| 2024 | 125-120 (51.0%, CI 45-57%), mean signed -0.004, sum -0.98, n=245 | 76-58 (56.7%, CI 48-65%), mean signed +0.032, sum +4.29, n=134 | 51% |
| 2025 | 116-133 (46.6%, CI 40-53%), mean signed -0.057, sum -14.29, n=249 | 70-69 (50.4%, CI 42-59%), mean signed +0.041, sum +5.76, n=139 | 51% |
| 2026 | 130-104 (55.6%, CI 49-62%), mean signed +0.104, sum +24.34, n=234 | 94-55 (63.1%, CI 55-70%), mean signed +0.237, sum +35.36, n=149 | 52% |

## Reproducing the legacy backtest window (May 11 - Nov 12, 2026)

Sessions in window: 130.

| Setup | Claimed | Reproduced (scored) | Flat | Days matched |
| --- | --- | --- | --- | --- |
| A | 22-10 (36 days) | 22-13 | 1 | 36 |
| B | 17-9 (26 days) | 16-10 | 0 | 26 |
| C | 11-4 (16 days) | 11-4 | 1 | 16 |
| M | 50/50 | 23-27 | 2 | 52 |

First candle green in window: 48.5% (claimed 51%).

The legacy backtest used TradingView BATS 5-minute bars and its own 09:20 print, so small differences are expected; large ones mean the claimed counts cannot be relied on.
