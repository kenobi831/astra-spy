# Other SPY tasks: summary snapshot, 2026-12-17

These are summaries, not full text. The full prompts are held by the scheduled tasks themselves (list_triggers). None of these tasks is modified by ASTRA.

## Weekday pre-market brief v2 (trig_013WJwWPAnHPeFSWKLqHtsPE)
- Schedule `CRON_TZ=America/Los_Angeles 52 4 * * 1-5` (4:52 PT / 7:52 ET); last updated 2026-11-02.
- Logs `call` (GREEN/RED for SPY close vs 9:30 open), `prob`, `gap_call`, `verdict`, `day_type`, `vix`, `math`, `drivers`, `wrong_if`, `logged_at` to ledger `calls/<date>`.
- Probability: start 50; calendar tilt (Mon +3 GREEN, Fri +2 GREEN, VIX < 15 +4 RED); top-3 news drivers classed priced-in (0) / developing (±2..5) / scheduled after open (0); active lessons rules; caps (event after 9:30 → 0.55, QUIET → 0.60, < 20 graded → 0.65, Brier ≥ 0.25 → 0.60).
- Day type from pre-open VIX: QUIET < 16.8, NORMAL 16.8–20.5, TREND-PRONE > 20.5.
- Its `call` is an input to the first-candle model (agree ±0.02, M-day lean 0.53).

## Weekday end-of-day grade v2 (trig_01UFhyj4BCkp7mThxRGq2kZ4)
- Schedule 13:40 PT weekdays; last updated 2026-11-02.
- Grades the brief: `result` (close vs open, FLAT within $0.05), `correct`, `brier`, `actual_gap`, `first_hour_*` (10:30 ET), `review`; maintains `meta/lessons` (watching → active with 3+ examples and > 50% look-back; retire after 5+ fires at ≤ 50%); posts to erikortega.com via Supabase.

## Weekly brief review (trig_01L59yQZn83QMmFoKbvkbN5e)
- Fridays 14:20 PT; last updated 2026-11-02. Summarises the week from the ledger, may prune `watching`, posts to erikortega.com.

## Version flags for the audit
- First-candle call and grade prompts: edited 2026-12-16 ~15:17 UTC (content of that edit not recorded) and 2026-12-17 15:15 UTC (learning loop). Calls before Dec 16, Dec 16–17, and from Dec 18 belong to different versions.
