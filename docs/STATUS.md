# Deliverable status, 2026-12-17

Scope change from the handoff (owner, 2026-12-17): the output is a CALL / PUT / SKIP signal with SPY levels. Section 5 (option quotes, costs, $60 account) is out of scope. Data must stay free (Alpaca free plan + TradingView Essential + daily forward collection).

| Deliverable | Status | Notes |
| --- | --- | --- |
| Read-only snapshots of prompts and ledger | Complete | `snapshots/2026-12-17/`. Brief, end-of-day and weekly prompts saved as summaries, not full text. |
| Change log | Complete | `CHANGELOG.md` |
| Separate ASTRA ledger | Complete | `astra_calls` collection, append-only; model card `astra_meta/astra-v1.0` |
| Reconciliation table | Partial | `audit/reconciliation.md`. Bar-level cross-check of each graded day against a second feed waits for Alpaca. Dec 1 prior close (-0.77 vs external) unresolved. |
| Source inventory | Complete | README "Data", `audit/external_closes.csv` (sources per row) |
| Reproduce A 22-10, C 11-4, brief 20-10 | Blocked | Needs SPY 5-min bars May 11 - Nov 12, 2026 from Alpaca. Denominators are short by 4, 1 and 2 days. |
| Frozen comparison forecast (09:20, 09:37 grade) | Complete, untested live | Tasks at 6:21 / 6:38 PT from 2026-12-18. Rules in `astra/frozen.py`; script dry-run on today's chart gives CALL 0.62 Setup A, same as legacy. |
| Comparison report (vs 50%, always green, gap sign, brief, legacy; CIs; calibration) | Partial | Legacy period done in `audit/reconciliation.md`. ASTRA's own report needs live days. |
| Tests | Complete for what exists | 20 passing: late calls, +/-2c flats, exact gap thresholds, print window, zero gap, missing inputs, audit totals. Breakout tests (missing bars, failed confirmation, same-bar stop/target) come with the breakout code. |
| Breakout test (OR5/15/30) | Not started | Waits for Alpaca history; free IEX volume may force the relative-volume and VWAP filters to be labelled as proxies. |
| Daily 1-min bar collection | Not started | Will run on the Mac with Alpaca keys. |
| FVG, retest, measured-move, trailing exits | Not started | After the base breakout. |
| Walk-forward (5 years, 24m dev / 6m val, 12m holdout) | Not started | Depends on how much free history Alpaca returns. |
| Option expectancy, $60 feasibility | Out of scope | Owner decision. |
| Morning checklist | Complete | `docs/MORNING_CHECKLIST.md` |

## Known risks

- The 6:21 task reads the chart only. If the chart is not SPY 5m at 09:21 ET, or does not hold the prior session, it logs SKIP. The legacy 6:20 task normally leaves the chart on SPY 5m.
- With only about 3 days of 5-minute bars held by the chart, a missed grade can only be caught up for a few days.
- Calendar is hard-coded through 2027-12-31.
