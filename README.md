# ASTRA SPY v1.0

Research project testing (1) a frozen SPY first-candle forecast and (2) an opening-range breakout signal, kept separate from the legacy first-candle model. Research only: nothing here places, prepares, changes or cancels orders. Output is CALL, PUT or SKIP plus SPY levels; option P&L and account sizing are out of scope (owner decision, 2026-12-17).

| Path | What |
| --- | --- |
| `snapshots/2026-12-17/` | Read-only copies of the legacy ledger and task prompts. Never edited. |
| `audit/` | Section 2 audit: `audit.py`, `reconciliation.md/.csv`, `FINDINGS.md`, external closes used. |
| `astra/frozen.py` | Reference implementation of the frozen first-candle rules and grading. |
| `tasks/` | Exact prompts of the two ASTRA scheduled tasks (6:21 and 6:38 PT, weekdays). |
| `tests/` | `python3 -m pytest -q tests` |
| `docs/STATUS.md` | Every deliverable marked complete, partial or blocked. |
| `docs/MORNING_CHECKLIST.md` | One-page morning checklist. |
| `CHANGELOG.md` | Every change, dated. |

## Ledger

ASTRA writes only to collection `astra_calls` of the SPY Call Ledger artifact (slug `Nvi1nFYUn1G55LqbiXGbAq`); the model card is `astra_meta/astra-v1.0`. Document ids: `<date>__astra-v1.0__fc-frozen` (forecast), `...__grade` (grade), `...__corr-<n>` (correction, with source and reason). Append-only: nothing is ever overwritten or deleted. The legacy `calls` collection is read for the brief's `call` field and the legacy `fc_call` only.

## Data

- Live: TradingView on the owner's Mac (Essential plan, read-only use; about 3 days of 5-minute bars loaded at a time).
- History: Alpaca free market-data API (paper account keys stored only on the owner's Mac, never in this repo). Not yet connected.
- Secrets: `.env` and `*.key` are git-ignored. Never commit keys.
