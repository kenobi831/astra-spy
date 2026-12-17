"""ASTRA v1.0 opening-range breakout on SPY 1-minute bars (handoff section 4, underlying only).

All prices SPY dollars. One attempt per variant per day. No options, no account sizing.
Deviations from the handoff, all labelled in outputs:
- Entry E is the OPEN of the 1-minute bar after the confirmation bar (no quote history:
  "bar proxy"). VWAP is exact: cumulative sum(vw*v)/sum(v) of SIP 1-minute bars from 09:30.
- News filter: no historical economic calendar is available for free. Variant "news=strict"
  assumes a major release at 10:00 ET on every session (unknown calendar means skip);
  "news=off" applies no release filter.
- Same-bar stop/target: 1-minute bars are the finest data, so the stop is assumed first.
"""
from dataclasses import dataclass, field, asdict
import numpy as np

OR_LEN = {"OR5": 5, "OR15": 15, "OR30": 30}


@dataclass(frozen=True)
class Params:
    or_name: str = "OR15"
    atr_band: bool = True
    atr_lo: float = 0.10
    atr_hi: float = 0.45
    rvol: bool = True
    rvol_min: float = 1.20
    body: bool = True          # body >= 0.5W, close location, and side restriction
    body_min: float = 0.50
    loc_hi: float = 0.70
    vwap: bool = True
    level: bool = True
    level_mult: float = 1.5
    news: str = "off"          # off | strict
    buf_frac: float = 0.05
    buf_min: float = 0.05
    ext_frac: float = 0.25
    stop_frac: float = 0.15
    target_r: float = 1.5
    early_exit_min: int = 5
    early_exit_mfe_r: float = 0.5
    max_hold_min: int = 20
    last_entry_m: int = 630    # entries must be before 10:30
    hard_exit_m: int = 650     # exit no later than 10:50
    entry_delay_bars: int = 0  # stress: extra 1-minute bars between confirmation and entry
    cost_per_side: float = 0.01  # SPY $ per share per side (spread/slippage assumption)


@dataclass
class Day:
    date: object
    m: np.ndarray      # bar start minute (ET) for regular-session bars 570..959
    o: np.ndarray
    h: np.ndarray
    l: np.ndarray
    c: np.ndarray
    v: np.ndarray
    vw: np.ndarray
    atr_prev: float          # Wilder ATR(14) through yesterday
    rvol_base: dict          # OR name -> median cumulative OR volume of 20 earlier full sessions (nan if <20)
    prior_high: float
    prior_low: float
    pm_high: float           # 04:00-09:30 extremes (nan if none)
    pm_low: float
    complete: bool           # all 390 regular bars present and not a shortened session


def simulate(day: Day, p: Params):
    """Return a dict describing the attempt: status 'trade' or 'skip:<reason>'."""
    L = OR_LEN[p.or_name]
    out = {"date": day.date, "or": p.or_name}
    if not day.complete:
        return {**out, "status": "skip:feed_or_shortened"}
    idx = {mm: i for i, mm in enumerate(day.m)}
    if any((570 + k) not in idx for k in range(L)):
        return {**out, "status": "skip:missing_or_bars"}
    orng = slice(idx[570], idx[570 + L - 1] + 1)
    H, Lo = day.h[orng].max(), day.l[orng].min()
    W = H - Lo
    O, C = day.o[idx[570]], day.c[idx[570 + L - 1]]
    if W <= 0:
        return {**out, "status": "skip:zero_width"}
    cumpv = np.cumsum(day.vw * day.v)
    cumv = np.cumsum(day.v)
    vwap = np.divide(cumpv, cumv, out=np.full_like(cumpv, np.nan), where=cumv > 0)
    out.update(H=H, L=Lo, W=W, O=O, C=C)
    if p.atr_band:
        if not np.isfinite(day.atr_prev):
            return {**out, "status": "skip:no_atr_history"}
        x = W / day.atr_prev
        out["w_atr"] = x
        if not (p.atr_lo <= x <= p.atr_hi):
            return {**out, "status": "skip:atr_band"}
    if p.rvol:
        base = day.rvol_base.get(p.or_name, np.nan)
        if not np.isfinite(base) or base <= 0:
            return {**out, "status": "skip:no_rvol_history"}
        rv = day.v[orng].sum() / base
        out["rvol"] = rv
        if rv < p.rvol_min:
            return {**out, "status": "skip:rvol"}
    side = None
    if p.body:
        if abs(C - O) / W < p.body_min:
            return {**out, "status": "skip:body"}
        loc = (C - Lo) / W
        if C > O and loc >= p.loc_hi:
            side = "long"
        elif C < O and loc <= 1 - p.loc_hi:
            side = "short"
        else:
            return {**out, "status": "skip:close_location"}
        if p.vwap:
            vor = vwap[idx[570 + L - 1]]
            if (side == "long" and not C > vor) or (side == "short" and not C < vor):
                return {**out, "status": "skip:or_close_vs_vwap"}
    B = max(p.buf_min, p.buf_frac * W)
    start = idx[570 + L - 1] + 1
    trig = None
    for i in range(start, len(day.m)):
        if day.m[i] + 2 + p.entry_delay_bars >= p.last_entry_m + 1:  # entry bar would start at/after 10:30
            break
        ci = day.c[i]
        if side in (None, "long") and ci > H + B:
            trig, sd = i, "long"; break
        if side in (None, "short") and ci < Lo - B:
            trig, sd = i, "short"; break
    if trig is None:
        return {**out, "status": "skip:no_breakout"}
    out["side"] = sd
    sgn = 1 if sd == "long" else -1
    edge = H if sd == "long" else Lo
    i2 = trig + 1
    if i2 >= len(day.m) or day.m[i2] != day.m[trig] + 1:
        return {**out, "status": "skip:missing_bar_after_trigger"}
    c1, c2 = day.c[trig], day.c[i2]
    ok = sgn * (c2 - edge) > 0 and sgn * (c2 - edge) <= p.ext_frac * W
    if p.vwap:
        ok = ok and sgn * (c1 - vwap[trig]) > 0 and sgn * (c2 - vwap[i2]) > 0
    if not ok:
        return {**out, "status": "skip:failed_confirmation"}
    ie = i2 + 1 + p.entry_delay_bars
    if ie >= len(day.m) or day.m[ie] != day.m[i2] + 1 + p.entry_delay_bars:
        return {**out, "status": "skip:missing_entry_bar"}
    em = day.m[ie]
    if em >= p.last_entry_m:
        return {**out, "status": "skip:after_1030"}
    E = day.o[ie]
    ok = sgn * (E - edge) > 0 and sgn * (E - edge) <= p.ext_frac * W
    if p.vwap:
        ok = ok and sgn * (E - vwap[i2]) > 0
    if not ok:
        return {**out, "status": "skip:entry_check"}
    S = H - p.stop_frac * W if sd == "long" else Lo + p.stop_frac * W
    R = abs(E - S)
    out.update(entry_m=int(em), E=E, S=S, R=R, B=B)
    if p.level:
        lv = [x for x in (day.prior_high, day.prior_low, day.pm_high, day.pm_low) if np.isfinite(x)]
        ahead = [sgn * (x - E) for x in lv if sgn * (x - E) > 0]
        out["level_dist_r"] = (min(ahead) / R) if ahead else None
        if ahead and min(ahead) < p.level_mult * R:
            return {**out, "status": "skip:level_too_close"}
    if p.news == "strict" and em - 5 <= 600 <= em + 20:
        return {**out, "status": "skip:news_window"}
    T = E + sgn * p.target_r * R
    last_m = min(em + p.max_hold_min - 1, p.hard_exit_m - 1)
    mfe = mae = 0.0
    exit_px = reason = None
    for j in range(ie, len(day.m)):
        if day.m[j] > last_m:
            break
        if j > ie and day.m[j] != day.m[j - 1] + 1:
            return {**out, "status": "unresolved:missing_bar_in_trade"}
        oj, hj, lj, cj = day.o[j], day.h[j], day.l[j], day.c[j]
        fav, adv = (hj - E, E - lj) if sd == "long" else (E - lj, hj - E)
        if j > ie and sgn * (oj - S) <= 0:          # gapped through the stop
            exit_px, reason = oj, "stop_gap"; break
        hit_s = (lj <= S) if sd == "long" else (hj >= S)
        hit_t = (hj >= T) if sd == "long" else (lj <= T)
        if hit_s:
            exit_px, reason = S, ("stop_same_bar_as_target" if hit_t else "stop"); break
        if hit_t:
            exit_px, reason = T, "target"; mfe = max(mfe, fav); break
        mfe, mae = max(mfe, fav), max(mae, adv)
        if day.m[j] == em + p.early_exit_min - 1 and mfe < p.early_exit_mfe_r * R:
            exit_px, reason = cj, "early_no_progress"; break
        if day.m[j] == last_m:
            exit_px, reason = cj, "time"; break
    if exit_px is None:
        return {**out, "status": "unresolved:no_exit"}
    gross = sgn * (exit_px - E)
    net = gross - 2 * p.cost_per_side
    return {**out, "status": "trade", "exit": exit_px, "exit_reason": reason, "exit_m": int(day.m[j]),
            "gross": gross, "net": net, "r_gross": gross / R, "r_net": net / R,
            "mfe_r": mfe / R, "mae_r": mae / R, "minutes": int(day.m[j] - em + 1)}
