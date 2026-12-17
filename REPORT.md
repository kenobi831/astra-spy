# ASTRA SPY v1.0: report and verdicts (2026-12-17)

Research only. Data: Alpaca SIP 1-minute SPY bars, raw prices, 2021-06-01 to 2026-12-17 (1,395 sessions, free plan, full consolidated feed with per-bar VWAP); the legacy ledger snapshot; TradingView for live runs. Option quotes and account sizing are out of scope by owner decision.

## Verdicts

**1. First-candle direction: a small, real edge in the A/B/C setups; no edge on M days; the legacy record overstates it.**
- Over 1,363 graded sessions, the frozen rules with M following the gap sign hit 49.6% (CI 47-52%): no better than a coin. Always-green was 52.2%.
- A, B and C alone (M abstaining) hit 55.1% (CI 52-59%, n=781), mean signed move +$0.047 per call. A 54.8%, B 54.2%, C 57.0%. 2026 was the best year (63%); 2022 and 2025 were near 50%.
- The legacy backtest window (May 11 - Nov 12, 2026) reproduces on day counts (A 36, B 26, C 16) and on C (11-4 + 1 flat), but not on A (22-13, not 22-10) or B (16-10, not 17-9). Its 69/65/73% came from the strongest stretch of the strongest year.
- M days: following the gap sign hit 42.3% (n=582); fading it would have hit about 58%. Logged as hypothesis H1, not a rule.
- Live (Nov 13 - Dec 17): legacy 12-6 timely, the same as the morning brief alone on those days. The frozen ASTRA forecast starts Dec 18 and will be compared against both.

**2. Opening-range breakout (underlying): no evidence of an edge. Not promoted.**
- Primary OR15 with every handoff filter: 49 development trades over 4.5 years, 45% wins, +0.075R mean net, profit factor 1.16, 95% block-bootstrap interval -0.23R to +0.39R. Removing the 5 best trades makes it -0.083R. Holdout (Dec 17, 2025 - Dec 16, 2026): 5 trades, -0.074R.
- OR5 loses in development (-0.45R, bootstrap upper bound below zero) and in holdout. OR30: +0.12R on 33 development trades, -0.26R on 3 holdout trades.
- Plain breakouts lose at every range length (OR5 -0.19R on 420 trades, OR15 -0.03R on 562, OR30 -0.06R on 506). The filters cut trades by about 90% and move OR15 only to roughly break-even.
- Hurdles: 1 of 5 passed (stressed expectancy). Out-of-sample trades 5 vs 200 required; the filter stack cannot produce 200 out-of-sample trades in any realistic window (about 11 trades a year).
- The strict news proxy (release assumed at 10:00 every day) leaves 7 development trades, all losers.

**3. Option expectancy: not evaluated** (out of scope; no option quotes used). Underlying R does not translate into option R.

**4. $60 account feasibility: not evaluated** (out of scope; owner decision). For the record, 0.5% of $60 is $0.30, below the price of any SPY option contract.

## Where each output is

| Output | File |
| --- | --- |
| Legacy audit and reconciliation | `audit/FINDINGS.md`, `audit/reconciliation.md` |
| First-candle 5.5-year backtest | `research/out/firstcandle_report.md`, `research/out/firstcandle_days.csv` |
| Breakout study (ablations, holdout, windows, stresses, hurdles) | `research/out/breakout_report.md`, `research/out/breakout_or15_full_all.csv` |
| Pre-registration | `docs/PREREGISTRATION.md` |
| Hypotheses log | `docs/HYPOTHESES.md` |
| Live forecast/grade prompts | `tasks/` |

## Method notes and deviations

- Entry price is the open of the 1-minute bar after confirmation (no quote history). VWAP is exact from SIP bar VWAP x volume.
- Same-bar stop and target count as a stop (no finer data). Gap through the stop fills at the bar open.
- No free historical economic calendar: news filter reported off and as a strict proxy.
- Early closes from an explicit NYSE list, cross-checked against volume; those sessions are skipped for breakouts and use a 13:00 close for prior-day inputs.
- The "plain + vwap" rows equal plain: a close beyond the range buffer was essentially always on the right side of session VWAP, so VWAP only bites together with the body filter.
- Costs are SPY share slippage only ($0.01 per side, $0.02 stress).

## Reproduce

```
python3 data/fetch_alpaca.py ~/astra-data 2021-06 2026-12   # on the Mac, keys in ~/astra-data/alpaca.env
python3 -c "import sys; sys.path.insert(0,'.'); from astra.data import load_minutes; load_minutes('~/astra-data/1min'.replace('~', __import__('os').path.expanduser('~'))).to_pickle('min.pkl')"
python3 research/firstcandle_backtest.py min.pkl
python3 -c "import sys,pickle,pandas as pd; sys.path.insert(0,'.'); from astra.prep import build_days; pickle.dump(build_days(pd.read_pickle('min.pkl')), open('days.pkl','wb'))"
python3 research/breakout_study.py days.pkl
python3 -m pytest -q tests
```
