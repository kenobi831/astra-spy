# Breakout pre-registration (written 2026-12-17, before any holdout-only result was computed)

- Primary variant: OR15 with all handoff filters (ATR band, relative volume, body/close location/side, VWAP, level clearance), news filter OFF (no calendar available). Parameters are exactly the handoff's; nothing is tuned.
- Secondary (reported, not promoted): OR5 and OR30 with the same filters; OR15 with the strict news proxy (a release assumed at 10:00 ET every session).
- Development period: first eligible session through 2025-12-16. Rolling 24-month development / 6-month validation windows are reported for stability only; since no parameter is fitted, no window selects anything.
- Holdout: 2025-12-17 through 2026-12-16 (12 months), evaluated once.
- Disclosure: one quick full-period count per OR variant (trades and mean R, holdout included) was printed while checking that the engine runs. No parameter or variant choice was made from it.
- Hurdles for any production candidate (handoff section 6): >= 200 out-of-sample trades, net profit factor >= 1.25, lower 95% block-bootstrap bound on mean net result > 0, positive holdout, positive stressed expectancy. Failing any hurdle means "not promoted".
- Costs: SPY underlying, $0.01 per share per side baseline ($0.02 stress). Option results are out of scope.
