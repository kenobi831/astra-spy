# Audit and reconciliation: legacy first-candle record

Source: ledger snapshot 2026-12-17 (read-only) plus `external_closes.csv`. Grades recomputed in integer cents (>+2c GREEN, <-2c RED, else FLAT). Reference totals in the handoff are checked, not assumed.

## Headline totals

| Sample | Result |
| --- | --- |
| All graded (incl. late Nov 13) | 12-7 (63.2%, 95% CI 41-81%), Brier 0.2343, signed SPY move +10.73 |
| Timely (excl. late) | 12-6 (66.7%, 95% CI 44-84%), Brier 0.2266, signed SPY move +12.73 |
| Timely, excl. Nov 23 | 11-6 (64.7%, 95% CI 41-83%), Brier 0.2296, signed SPY move +7.02 |
| Timely, clean inputs only (no web-derived) | 11-6 (64.7%, 95% CI 41-83%), Brier 0.2296, signed SPY move +7.02 |
| Timely 0.62 calls | 5-1 (83.3%, 95% CI 44-97%), Brier 0.1844, signed SPY move +2.02 |
| Last 8 graded | 7-1 |
| Last 9 graded | 7-2 |

Signed SPY move = (first-candle close - open) x +1 for a GREEN call, -1 for RED. It is the underlying move only, never option P&L.

## Baselines on the same timely dates

| Forecast | Right-Wrong | Hit % |
| --- | --- | --- |
| Legacy model | 12-6 | 67% (n=18) |
| Always GREEN | 10-8 | 56% (n=18) |
| Gap sign seen at 9:20 | 8-10 | 44% (n=18) |
| Morning brief call | 12-6 | 67% (n=18) |

Constant 50% forecast Brier = 0.2500. The brief is an input to the legacy model, so agreement with it is not independent evidence.

## By setup (timely)

| Setup | Right-Wrong | Signed move |
| --- | --- | --- |
| A | 2-2 | +0.11 |
| B | 3-0 | +3.22 |
| C | 2-1 | +4.27 |
| M | 5-3 | +5.13 |

## Coverage of eligible sessions

Eligible sessions 2026-11-13 to 2026-12-17: 24 (Nov 26 holiday excluded; Nov 27 early close kept and flagged).

| Status | Count | Dates |
| --- | --- | --- |
| clean | 17 | 11-16, 11-19, 11-24, 11-25, 11-27, 11-30, 12-01, 12-02, 12-03, 12-04, 12-07, 12-09, 12-10, 12-11, 12-14, 12-15, 12-17 |
| web | 1 | 11-23 |
| late | 1 | 11-13 |
| flat | 0 |  |
| ungraded | 1 | 11-20 |
| missing | 4 | 11-17, 11-18, 12-08, 12-16 |

## Per-day reconciliation

| Date | Ver | Status | Setup | Call | Result | Move (c) | Prev close ledger / external (diff) | Flags |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-17 | legacy-v0b | clean | A | GREEN 0.62 | GREEN | 182 | 696.1 / 696.1 (+0.00) |  |
| 2026-12-16 | legacy-v0b | missing |  |   |  |  |  |  |
| 2026-12-15 | legacy-v0 | clean | C | RED 0.62 | RED | -40 |  |  |
| 2026-12-14 | legacy-v0 | clean | A | GREEN 0.62 | GREEN | 119 | 705.34 / 705.29 (+0.05) |  |
| 2026-12-11 | legacy-v0 | clean | M | GREEN 0.53 | GREEN | 203 | 703.46 / 703.5 (-0.04) |  |
| 2026-12-10 | legacy-v0 | clean | M | RED 0.53 | GREEN | 316 | 724.62 / 724.75 (-0.13) |  |
| 2026-12-09 | legacy-v0 | clean | M | GREEN 0.53 | GREEN | 212 | 724.36 / 724.36 (+0.00) |  |
| 2026-12-08 | legacy-v0 | missing |  |   |  |  |  |  |
| 2026-12-07 | legacy-v0 | clean | B | RED 0.62 | RED | -40 | 728.19 / 728.08 (+0.11) |  |
| 2026-12-04 | legacy-v0 | clean | M | GREEN 0.53 | GREEN | 163 | 738.99 / 739.18 (-0.19) |  |
| 2026-12-03 | legacy-v0 | clean | M | RED 0.53 | GREEN | 65 | 738.85 / 738.86 (-0.01) |  |
| 2026-12-02 | legacy-v0 | clean | M | RED 0.53 | GREEN | 26 | 739.25 / 739.05 (+0.20) |  |
| 2026-12-01 | legacy-v0 | clean | A | GREEN 0.58 | RED | -19 | 732.15 / 732.92 (-0.77) | prev_close_mismatch |
| 2026-11-30 | legacy-v0 | clean | M | GREEN 0.53 | GREEN | 11 | 731.01 / 728.32 (+2.69) | prev_close_mismatch, prior_is_early_close |
| 2026-11-27 | legacy-v0 | clean | A | GREEN 0.62 | RED | -271 | 716.76 / 716.7 (+0.06) | early_close_day |
| 2026-11-25 | legacy-v0 | clean | M | RED 0.53 | RED | -331 | 718.86 / 718.78 (+0.08) |  |
| 2026-11-24 | legacy-v0 | clean | B | RED 0.62 | RED | -92 | 722.41 / 722.29 (+0.12) |  |
| 2026-11-23 | legacy-v0 | web | C | RED 0.58 | RED | -571 | 689.81 / 689.81 (+0.00) | web_derived_input |
| 2026-11-20 | legacy-v0 | ungraded | B | RED 0.62 |  |  | 715.84 / 715.87 (-0.03) | web_derived_input |
| 2026-11-19 | legacy-v0 | clean | C | RED 0.58 | GREEN | 184 | 730.33 / 730.2 (+0.13) |  |
| 2026-11-18 | legacy-v0 | missing |  |   |  |  |  |  |
| 2026-11-17 | legacy-v0 | missing |  |   |  |  |  |  |
| 2026-11-16 | legacy-v0 | clean | B | RED 0.58 | RED | -190 | 754.26 / 754.37 (-0.11) |  |
| 2026-11-13 | legacy-v0 | late | A | GREEN 0.61 | RED | -200 | 757.25 / 757.12 (+0.13) | late, web_derived_input, graded_by_eye |
