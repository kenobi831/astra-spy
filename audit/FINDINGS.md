# Audit findings, 2026-12-17

Run `python3 audit/audit.py` to regenerate `reconciliation.md` and `reconciliation.csv` from the read-only snapshot. The handoff's reference totals reproduce exactly; the findings below are what the audit adds.

## 1. Reference totals reproduce

| Check | Handoff | Audit |
| --- | --- | --- |
| All graded | 12-7 | 12-7 |
| Timely (Nov 13 late call excluded) | 12-6 | 12-6 (66.7%, 95% CI 44-84%) |
| Last 8 / last 9 graded | 7-1 / 7-2 | 7-1 / 7-2 |
| Signed SPY move, timely 18 | +12.73 | +12.73 |
| Signed SPY move, without Nov 23 (17) | +7.02 | +7.02 |
| Six graded 0.62 calls | 5-1, +2.02 | 5-1, +2.02 |
| Missing predictions | Nov 17, 18, Dec 8, 16 | same |
| Nov 20 | ungraded | ungraded (left as is) |

No integer-cent regrade differs from the ledger's `fc_result`. No graded day is FLAT.

## 2. The setup layer has added nothing over the morning brief so far

On the 18 timely days the morning brief's own GREEN/RED call matched the first candle 12-6, the same as the legacy model. The model and the brief agreed on 14 days. On the 4 days they disagreed the model was right twice (Nov 16, Nov 23) and the brief twice (Nov 19, Dec 1). So far the A/B/C/M setups have not beaten simply copying the brief. With n = 18 this proves nothing either way. The frozen ASTRA comparison model must be judged against the brief baseline, not against 50%.

Other baselines on the same 18 days: always GREEN 10-8 (56%); gap sign seen at 9:20 8-10 (44%).

## 3. Nov 23: the +5% gap is real, the input was not

- The external closes agree: SPY closed 689.81 on Nov 20 and 722.29 on Nov 23. The S&P 500 rose 4.73% on Nov 23, ending a seven-session losing streak (multiple outlets).
- The ledger's open of 724.33 is +5.00% over 689.81, so the recorded actual gap is consistent with the day.
- The defect is the forecast input: the indication was derived from ES at about 7:56 ET (+2.30%, 705.68), not a SPY print from 9:10 ET or later. The open came in 2.64% above that indication. The setup (C) and call (RED) would have been the same at either gap, and the call was right.
- The day stays flagged `web_derived_input`. Results are shown with and without it.

## 4. Early-close bug in the legacy prior-day close

Nov 27 closed at 13:00 ET. The legacy script takes the prior day's close as the last bar before 16:00 with extended hours on, which picked up an after-hours price: 731.01 against an actual close of 728.32 (+2.69). This changed Nov 30's inputs:

| | Ledger (wrong close) | Corrected |
| --- | --- | --- |
| Prior day Nov 27 | 725.86 -> 731.01, GREEN | 725.86 -> 728.32, GREEN |
| Gap at 9:20 | -0.05% | +0.32% |
| Setup | M (lean with brief, 0.53) | A (0.60 base) |
| Call | GREEN | GREEN |

The call and the outcome do not change, so the record stands, but the setup label is wrong. ASTRA uses the regular-session close (last bar ending at or before the session's scheduled close) and skips shortened sessions, as the handoff requires.

## 5. Prior-close differences against an external daily close

Most differences are 0.00 to 0.20 dollars, consistent with TradingView's last 5-minute bar versus the official closing print. Two exceed 0.25:

- Nov 30 prior close (+2.69): the early-close bug above.
- Dec 1 prior close (-0.77): ledger 732.15 vs external 732.92. Not explained. The external value came through a summarised web fetch and needs a second source (Alpaca daily bars) before either is trusted.

## 6. Backtest denominators do not add up

| Claim | Wins + losses | Stated days | Unexplained |
| --- | --- | --- | --- |
| Setup A 22-10 | 32 | 36 | 4 |
| Setup C 11-4 | 15 | 16 | 1 |
| Setup B 17-9 | 26 | 26 | 0 |
| Brief vs first candle 20-10 | 30 | 32 | 2 |

The gaps are probably FLAT days, but that is unverified. Reproducing them needs SPY 5-minute bars for May 11 - Nov 12, 2026 (and the brief's calls from Sep 30), which TradingView Essential no longer has loaded. Status: blocked until the Alpaca history pull. These backtest figures must not be used to recalibrate anything until they are reproduced; that also applies to the legacy learning loop added on Dec 17, which uses them as priors.

## 7. Versions

| Version | Dates | Note |
| --- | --- | --- |
| legacy-v0 | Nov 13 - Dec 15 | original prompts |
| legacy-v0b | Dec 16 - Dec 17 | prompts edited 2026-12-16 ~15:17 UTC; content of the edit not recorded |
| legacy-v1 | from Dec 18 | learning loop (edited 2026-12-17 15:15 UTC) |
| astra-v1.0-frozen | from first ASTRA run | separate ledger, never pooled with legacy |

## 8. Not yet verified

- First-candle bars for every graded day against a second feed: blocked until the Alpaca 1-minute history (the TradingView chart holds only Dec 16-17).
- Nov 20's 9:30 bar: same.
- Nov 13 was graded by eye from a screenshot; it is excluded from the timely sample anyway.
- Dec 16 first candle per TradingView: 691.90 -> 691.85 (-5 cents, RED). No call was logged; no retroactive call is created.
