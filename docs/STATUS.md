# Deliverable status, 2026-12-17

Scope change from the handoff (owner, 2026-12-17): the output is a CALL / PUT / SKIP signal with SPY levels. Section 5 (option quotes, costs, $60 account) is out of scope. Data must stay free (Alpaca free plan + TradingView Essential + daily forward collection).

| Deliverable | Status | Notes |
| --- | --- | --- |
| Read-only snapshots of prompts and ledger | Complete | `snapshots/2026-12-17/`. Brief, end-of-day and weekly prompts saved as summaries, not full text. |
| Change log | Complete | `CHANGELOG.md` |
| Separate ASTRA ledger | Complete | `astra_calls` collection, append-only; model card `astra_meta/astra-v1.0` |
| Reconciliation table | Partial | `audit/reconciliation.md`. Bar-level cross-check of each graded day against a second feed waits for Alpaca. Dec 1 prior close (-0.77 vs external) unresolved. |
| Source inventory | Complete | README "Data", `audit/external_closes.csv` (sources per row) |
| Reproduce A 22-10, C 11-4, brief 20-10 | Partial | A reproduces 22-13 (+1 flat), B 16-10, C 11-4 (+1 flat), day counts exact. Brief 20-10 cannot be checked: the brief's own calls are in the ledger only from Sep 30. |
| Frozen comparison forecast (09:20, 09:37 grade) | Complete, untested live | Tasks at 6:21 / 6:38 PT from 2026-12-18. Rules in `astra/frozen.py`; script dry-run on today's chart gives CALL 0.62 Setup A, same as legacy. |
| Comparison report (vs 50%, always green, gap sign, brief, legacy; CIs; calibration) | Partial | Legacy period done in `audit/reconciliation.md`. ASTRA's own report needs live days. |
| Tests | Complete | 33 passing, incl. breakout: failed confirmation, no retry, same-bar stop/target, gap through stop, early exit, missing bars, zero width, 10:30 boundary, level filter, side restriction. |
| Breakout test (OR5/15/30) | Complete (underlying) | `research/out/breakout_report.md`. SIP data, exact VWAP. Entry is a bar proxy; news filter has no calendar. |
| History pull | Complete | `data/fetch_alpaca.py`; 1,395 sessions 2021-06..2026-12 on the Mac in ~/astra-data (not in the repo). |
| Daily forward collection | Not started | Rerunning the fetch script monthly covers it; no task created yet. |
| FVG, retest, measured-move, trailing exits | Not started | Base breakout shows no edge; recommend not spending effort here before the first-candle work. |
| Walk-forward (24m dev / 6m val, 12m holdout) | Complete | 5.5 years available; holdout Dec 17 2025 - Dec 16 2026 run once. |
| First-candle rules over 5.5 years | Complete | `research/out/firstcandle_report.md` |
| Bootstrap, stresses, hurdles | Complete | Breakout report sections 2, 4, 6. |
| Hypotheses log | Complete | `docs/HYPOTHESES.md` |
| Option expectancy, $60 feasibility | Out of scope | Owner decision. |
| Morning checklist | Complete | `docs/MORNING_CHECKLIST.md` |

## Known risks

- The 6:21 task reads the chart only. If the chart is not SPY 5m at 09:21 ET, or does not hold the prior session, it logs SKIP. The legacy 6:20 task normally leaves the chart on SPY 5m.
- With only about 3 days of 5-minute bars held by the chart, a missed grade can only be caught up for a few days.
- Calendar is hard-coded through 2027-12-31.
