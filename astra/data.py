"""Load Alpaca SPY 1-minute bars into per-session frames in exchange-local (ET) time.

Each bar's minute index m = minutes after ET midnight of the bar START (09:30 bar -> 570).
A 1-minute bar is complete at m+1.
"""
import glob, os
import numpy as np
import pandas as pd

ET = "America/New_York"


def load_minutes(folder):
    files = sorted(glob.glob(os.path.join(folder, "SPY_*.csv.gz")))
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    df["t"] = pd.to_datetime(df["t"], utc=True).dt.tz_convert(ET)
    df = df.drop_duplicates("t").sort_values("t").reset_index(drop=True)
    df["date"] = df["t"].dt.date
    df["m"] = df["t"].dt.hour * 60 + df["t"].dt.minute
    return df


def sessions(df):
    """Per-date summary of the regular session and quality flags."""
    rth = df[(df.m >= 570) & (df.m < 960)]
    g = rth.groupby("date")
    s = pd.DataFrame({
        "n_rth": g.size(),
        "first_m": g.m.min(),
        "last_m": g.m.max(),
        "open": g.o.first(),
        "high": g.h.max(),
        "low": g.l.min(),
        "close": g.c.last(),
        "volume": g.v.sum(),
    })
    # A full session ends at 15:59 and has (nearly) 390 bars; early closes end ~12:59.
    s["shortened"] = s.last_m < 945
    s["full"] = (~s.shortened) & (s.first_m == 570)
    s["missing_bars"] = np.where(s.shortened, 210 - s.n_rth, 390 - s.n_rth).clip(min=0)
    return s


def wilder_atr(s, n=14):
    """ATR(14) on regular-session OHLC, Wilder smoothing, value known after each session's close."""
    pc = s.close.shift(1)
    tr = pd.concat([s.high - s.low, (s.high - pc).abs(), (s.low - pc).abs()], axis=1).max(axis=1)
    atr = tr.copy() * np.nan
    vals = tr.values
    out = np.full(len(vals), np.nan)
    if len(vals) > n:
        out[n] = np.nanmean(vals[1:n + 1])
        for i in range(n + 1, len(vals)):
            out[i] = (out[i - 1] * (n - 1) + vals[i]) / n
    atr[:] = out
    return atr
