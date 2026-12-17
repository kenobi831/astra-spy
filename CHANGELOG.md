# Changelog

## 2026-12-17
- Created repo. Snapshotted legacy ledger (`calls`, 56 docs; `meta/lessons`) and the prompts of the first-candle call/grade (both before and after the 15:15 UTC learning-loop edit), plus summaries of the brief, end-of-day grade and weekly review tasks.
- Audit (`audit/`): handoff reference totals reproduce exactly. New findings: morning brief alone matched the legacy model 12-6 on the same 18 days; Nov 23 +5% gap confirmed real (input was ES-derived); early-close bug in legacy prior close (Nov 30 setup should be A, not M; call unchanged); backtest denominators short by 4 (A), 1 (C), 2 (brief).
- Created ledger collection `astra_calls` and model card `astra_meta/astra-v1.0` (frozen).
- Created scheduled tasks "ASTRA v1.0 first-candle forecast" (6:21 PT, trig_014XMRLhGUk2797BZ32JXcVQ) and "ASTRA v1.0 first-candle grade" (6:38 PT, trig_01Xb5nTQEaCH4APE4QgNdix6). Both read the chart only. Grade runs at 09:38 ET, not 09:37, to avoid the legacy grade's chart use at 09:37.
- Added `astra/frozen.py` and tests (20 passing).
- Legacy tasks untouched by ASTRA. (The legacy learning-loop edit earlier on Dec 17 was a separate owner request, recorded in the snapshots.)

## 2026-12-17 (afternoon)
- Pulled 1,395 sessions of Alpaca SIP 1-minute SPY bars (2021-06..2026-12) to the owner's Mac (`data/fetch_alpaca.py`); keys stay in ~/astra-data, outside the repo.
- Added NYSE early-close calendar (`astra/calendar.py`), data loaders, breakout engine (`astra/breakout.py`, `astra/prep.py`).
- First-candle backtest over 5.5 years and reproduction of the legacy May-Nov 2026 window.
- Breakout study with ablations, development vs holdout, rolling windows, block bootstrap, stresses, hurdles. Pre-registration written before holdout-only results.
- REPORT.md with verdicts; HYPOTHESES.md; 33 tests passing.
