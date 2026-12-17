# Morning checklist (Pacific time)

Research signals only. Nothing here is a trade instruction.

| Time PT | ET | What happens | What to check |
| --- | --- | --- | --- |
| before 4:50 | 7:50 | Mac awake, Claude desktop app open, TradingView running | Chart on SPY, 5 min, extended hours on |
| 4:52 | 7:52 | Morning brief logs its GREEN/RED call | Brief card arrived |
| 6:20 | 9:20 | Legacy first-candle call (learning model) | Push: "FIRST CANDLE: ..." |
| 6:21 | 9:21 | ASTRA frozen forecast: CALL / PUT / SKIP | Push: "ASTRA v1.0: ..." logged before 9:30 ET |
| 6:30 | 9:30 | Open | Don't touch the chart's symbol or timeframe until 6:40 |
| 6:37 | 9:37 | Legacy grade | Push: HIT / MISS |
| 6:38 | 9:38 | ASTRA grade | Push: record vs legacy, brief, always green, gap sign |

If the two first-candle calls disagree, that day is the most informative for the comparison; neither has priority.

If a push says SKIP or NOT GRADED, check the reason; repeated "chart not SPY 5m" means the chart was moved before 6:21 or 6:38.
