"""Backtest the frozen ASTRA v1.0 first-candle rules on Alpaca SIP 1-minute bars.

No morning-brief history exists before Sep 30 2026, so on M days the direction is the gap sign
(score 0.50). Results also shown with M abstaining. Also reproduces the legacy May 11 - Nov 12 2026
backtest counts (A 22-10, B 17-9, C 11-4 claimed).
Run: python3 research/firstcandle_backtest.py <minutes.pkl>
"""
import os, sys, math
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from astra.frozen import forecast, grade
from astra.calendar import EARLY_CLOSE, close_minute


def build(df):
    rows = []
    days = sorted(df.date.unique())
    by = {d: g for d, g in df.groupby("date")}
    for i in range(1, len(days)):
        d, p = days[i], days[i - 1]
        if d in EARLY_CLOSE:
            pass  # first candle is unaffected by today's early close
        pg, g = by[p], by[d]
        pr = pg[(pg.m >= 570) & (pg.m < close_minute(p))]
        if len(pr) < (36 if p in EARLY_CLOSE else 60) or pr.m.iloc[0] != 570:
            rows.append(dict(date=d, status="prior_incomplete")); continue
        pm = g[(g.m >= 550) & (g.m <= 560)]
        fc = g[(g.m >= 570) & (g.m <= 574)]
        if pm.empty:
            rows.append(dict(date=d, status="no_print")); continue
        if fc.empty or fc.m.iloc[0] != 570 or fc.m.iloc[-1] != 574:
            rows.append(dict(date=d, status="incomplete_first_candle")); continue
        f = forecast(pr.o.iloc[0], pr.c.iloc[-1], pm.c.iloc[-1])
        r = grade(f, fc.o.iloc[0], fc.c.iloc[-1])
        rows.append(dict(date=d, status=r["status"], setup=f.setup, direction=f.direction,
                         score=f.score, gap=f.gap_pct, prior_dir="GREEN" if pr.c.iloc[-1] > pr.o.iloc[0] else "RED",
                         result=r.get("result"), correct=r.get("correct"), brier=r.get("brier"),
                         signed=r.get("signed_move"), move_c=r.get("move_cents")))
    return pd.DataFrame(rows)


def wilson(k, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def summ(x):
    x = x[x.status == "scored"]
    n = len(x); w = int(x.correct.sum())
    lo, hi = wilson(w, n)
    return f"{w}-{n-w} ({(w/n if n else float('nan'))*100:.1f}%, CI {lo*100:.0f}-{hi*100:.0f}%), mean signed {x.signed.mean():+.3f}, sum {x.signed.sum():+.2f}, n={n}"


def report(t):
    L = ["# Frozen first-candle rules on 5.5 years of SPY 1-minute bars\n"]
    sc = t[t.status.isin(["scored", "flat"])]
    L.append(f"Data: Alpaca SIP 1-minute bars, raw prices, {t.date.min()} to {t.date.max()}. Sessions evaluated: {len(t)}; "
             f"status counts: {t.status.value_counts().to_dict()}. Print = close of the latest 1-minute bar starting 09:10-09:20 ET; "
             f"first candle = 09:30 bar open to 09:34 bar close; grade in integer cents, +/-2c flat. No brief history, so M uses the gap sign.\n")
    L.append("## Whole period\n")
    L.append("| Cut | Result |\n| --- | --- |")
    L.append(f"| All calls | {summ(t)} |")
    L.append(f"| A, B, C only (M abstains) | {summ(t[t.setup.isin(['A','B','C'])])} |")
    for s in "ABCM":
        L.append(f"| Setup {s} | {summ(t[t.setup == s])} |")
    base = sc[sc.result != "FLAT"]
    g = (base.result == "GREEN").mean()
    gs = base[base.gap != 0]
    gsr = ((gs.gap > 0) == (gs.result == "GREEN")).mean()
    L.append(f"| Always GREEN | {g*100:.1f}% of non-flat first candles were green (n={len(base)}) |")
    L.append(f"| Gap sign | {gsr*100:.1f}% (n={len(gs)}) |\n")
    L.append("## By year\n")
    L.append("| Year | All calls | A/B/C only | Always GREEN |\n| --- | --- | --- | --- |")
    for y, x in t.groupby(t.date.map(lambda d: d.year)):
        b = x[(x.status == "scored")]
        L.append(f"| {y} | {summ(x)} | {summ(x[x.setup.isin(['A','B','C'])])} | {(b.result=='GREEN').mean()*100:.0f}% |")
    L.append("")
    import datetime as dt
    w = t[(t.date >= dt.date(2026, 5, 11)) & (t.date <= dt.date(2026, 11, 12))]
    L.append("## Reproducing the legacy backtest window (May 11 - Nov 12, 2026)\n")
    L.append(f"Sessions in window: {len(w)}.\n")
    L.append("| Setup | Claimed | Reproduced (scored) | Flat | Days matched |\n| --- | --- | --- | --- | --- |")
    claim = {"A": "22-10 (36 days)", "B": "17-9 (26 days)", "C": "11-4 (16 days)", "M": "50/50"}
    for s in "ABCM":
        x = w[w.setup == s]; sc_ = x[x.status == "scored"]
        L.append(f"| {s} | {claim[s]} | {int(sc_.correct.sum())}-{int((~sc_.correct.astype(bool)).sum())} | {int((x.status=='flat').sum())} | {len(x)} |")
    fcg = w[w.status.isin(["scored","flat"])]
    L.append(f"\nFirst candle green in window: {(fcg.result=='GREEN').mean()*100:.1f}% (claimed 51%).\n")
    L.append("The legacy backtest used TradingView BATS 5-minute bars and its own 09:20 print, so small differences are expected; large ones mean the claimed counts cannot be relied on.\n")
    return "\n".join(L)


if __name__ == "__main__":
    df = pd.read_pickle(sys.argv[1])
    t = build(df)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
    os.makedirs(out, exist_ok=True)
    t.to_csv(os.path.join(out, "firstcandle_days.csv"), index=False)
    rep = report(t)
    open(os.path.join(out, "firstcandle_report.md"), "w").write(rep)
    print(rep)
