"""Build breakout Day objects from the minute frame (no look-ahead: every input is known by its use time)."""
import numpy as np
import pandas as pd
from .breakout import Day, OR_LEN
from .calendar import EARLY_CLOSE, close_minute


def build_days(df):
    by = {d: g for d, g in df.groupby("date")}
    dates = sorted(by)
    rows = []
    for d in dates:
        g = by[d]
        r = g[(g.m >= 570) & (g.m < close_minute(d))]
        rows.append(dict(date=d, open=r.o.iloc[0] if len(r) else np.nan, high=r.h.max(), low=r.l.min(),
                         close=r.c.iloc[-1] if len(r) else np.nan, n=len(r), early=d in EARLY_CLOSE,
                         first=r.m.iloc[0] if len(r) else -1,
                         **{f"orv_{k}": r[r.m < 570 + L].v.sum() for k, L in OR_LEN.items()}))
    s = pd.DataFrame(rows).set_index("date")
    # Wilder ATR(14) on regular sessions; value at row i uses sessions <= i, applied to day i+1.
    pc = s.close.shift(1)
    tr = pd.concat([s.high - s.low, (s.high - pc).abs(), (s.low - pc).abs()], axis=1).max(axis=1).values
    atr = np.full(len(s), np.nan)
    n = 14
    if len(s) > n:
        atr[n] = np.mean(tr[1:n + 1])
        for i in range(n + 1, len(s)):
            atr[i] = (atr[i - 1] * (n - 1) + tr[i]) / n
    s["atr"] = atr
    s["full"] = (~s.early) & (s.n == 390) & (s["first"] == 570)
    out = []
    full_hist = {k: [] for k in OR_LEN}
    for i, d in enumerate(dates):
        g = by[d]
        r = g[(g.m >= 570) & (g.m < 960)]
        pm = g[(g.m >= 240) & (g.m < 570)]
        base = {k: (float(np.median(full_hist[k][-20:])) if len(full_hist[k]) >= 20 else np.nan) for k in OR_LEN}
        prev = s.iloc[i - 1] if i > 0 else None
        out.append(Day(
            date=d, m=r.m.values.astype(int), o=r.o.values, h=r.h.values, l=r.l.values, c=r.c.values,
            v=r.v.values.astype(float), vw=r.vw.values.astype(float),
            atr_prev=float(s.atr.iloc[i - 1]) if i > 0 else np.nan,
            rvol_base=base,
            prior_high=float(prev.high) if prev is not None else np.nan,
            prior_low=float(prev.low) if prev is not None else np.nan,
            pm_high=float(pm.h.max()) if len(pm) else np.nan,
            pm_low=float(pm.l.min()) if len(pm) else np.nan,
            complete=bool(s.full.iloc[i]),
        ))
        if s.full.iloc[i]:
            for k in OR_LEN:
                full_hist[k].append(s[f"orv_{k}"].iloc[i])
    return out
