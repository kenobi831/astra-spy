"""Synthetic-bar tests for the breakout engine: failed confirmation, same-bar stop/target,
missing bars, zero width, 10:30 cutoff, gap through stop, early no-progress exit, level filter."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from astra.breakout import Day, Params, simulate

PLAIN = dict(atr_band=False, rvol=False, body=False, vwap=False, level=False, cost_per_side=0.0)


def mkday(bars, start=570, complete=True, **kw):
    """bars: list of (o,h,l,c) for consecutive minutes from `start`; padded flat to 390 bars."""
    full = list(bars) + [(bars[-1][3],) * 4] * (390 - len(bars))
    a = np.array(full, dtype=float)
    m = np.arange(start, start + 390)
    d = dict(date="t", m=m, o=a[:, 0], h=a[:, 1], l=a[:, 2], c=a[:, 3], v=np.ones(390) * 1000,
             vw=(a[:, 1] + a[:, 2]) / 2, atr_prev=10.0, rvol_base={"OR5": 1000, "OR15": 1000, "OR30": 1000},
             prior_high=np.nan, prior_low=np.nan, pm_high=np.nan, pm_low=np.nan, complete=complete)
    d.update(kw)
    return Day(**d)


# OR5 range 100-101 (W=1, B=0.05)
OR = [(100.5, 101, 100, 100.8)] + [(100.5, 101, 100, 100.5)] * 3 + [(100.5, 101, 100, 100.9)]


def p(**k):
    return Params(or_name="OR5", **{**PLAIN, **k})


def test_long_target():
    bars = OR + [(100.9, 101.1, 100.9, 101.10),   # trigger close > 101.05
                 (101.1, 101.2, 101.1, 101.15),   # confirm: >101 and <=101.25
                 (101.15, 101.2, 101.1, 101.2),   # entry at open 101.15; S=100.85, R=0.30, T=101.60
                 (101.2, 101.7, 101.2, 101.6)]
    r = simulate(mkday(bars), p())
    assert r["status"] == "trade" and r["exit_reason"] == "target"
    assert abs(r["E"] - 101.15) < 1e-9 and abs(r["r_gross"] - 1.5) < 1e-9


def test_failed_confirmation_too_extended():
    bars = OR + [(100.9, 101.1, 100.9, 101.10), (101.1, 101.4, 101.1, 101.30)]  # 101.30 > H+0.25W
    assert simulate(mkday(bars), p())["status"] == "skip:failed_confirmation"


def test_failed_confirmation_back_inside():
    bars = OR + [(100.9, 101.1, 100.9, 101.10), (101.1, 101.1, 100.9, 100.95)]
    assert simulate(mkday(bars), p())["status"] == "skip:failed_confirmation"


def test_no_retry_after_failed_confirmation():
    bars = OR + [(100.9, 101.1, 100.9, 101.10), (101.1, 101.1, 100.9, 100.95),
                 (100.95, 101.2, 100.95, 101.10), (101.1, 101.2, 101.1, 101.15)]
    assert simulate(mkday(bars), p())["status"] == "skip:failed_confirmation"


def test_same_bar_stop_and_target_assumes_stop():
    bars = OR + [(100.9, 101.1, 100.9, 101.10), (101.1, 101.2, 101.1, 101.15),
                 (101.15, 101.7, 100.8, 101.2)]   # entry bar spans both S and T
    r = simulate(mkday(bars), p())
    assert r["exit_reason"] == "stop_same_bar_as_target" and r["r_gross"] < 0


def test_gap_through_stop_fills_at_open():
    bars = OR + [(100.9, 101.1, 100.9, 101.10), (101.1, 101.2, 101.1, 101.15),
                 (101.15, 101.3, 101.1, 101.25), (100.5, 100.6, 100.4, 100.5)]
    r = simulate(mkday(bars), p())
    assert r["exit_reason"] == "stop_gap" and abs(r["exit"] - 100.5) < 1e-9


def test_early_exit_without_progress():
    flat = (101.15, 101.18, 101.12, 101.15)
    bars = OR + [(100.9, 101.1, 100.9, 101.10), (101.1, 101.2, 101.1, 101.15)] + [flat] * 6
    r = simulate(mkday(bars), p())
    assert r["exit_reason"] == "early_no_progress" and r["minutes"] == 5


def test_missing_or_bar():
    d = mkday(OR + [(100.9, 101.1, 100.9, 101.1)])
    keep = d.m != 572
    d = Day(**{**d.__dict__, "m": d.m[keep], "o": d.o[keep], "h": d.h[keep], "l": d.l[keep],
               "c": d.c[keep], "v": d.v[keep], "vw": d.vw[keep]})
    assert simulate(d, p())["status"] == "skip:missing_or_bars"


def test_incomplete_session_skipped():
    assert simulate(mkday(OR, complete=False), p())["status"] == "skip:feed_or_shortened"


def test_zero_width():
    assert simulate(mkday([(100, 100, 100, 100)] * 5), p())["status"] == "skip:zero_width"


def test_entry_cutoff_1030_boundary():
    tail = [(100.9, 101.1, 100.9, 101.10), (101.1, 101.2, 101.1, 101.15), (101.15, 101.2, 101.1, 101.2)]
    q = (100.5, 100.9, 100.1, 100.5)
    r = simulate(mkday(OR + [q] * 52 + tail), p())      # trigger 10:27, entry 10:29 -> allowed
    assert r["status"] == "trade" and r["entry_m"] == 629
    r = simulate(mkday(OR + [q] * 53 + tail), p())      # trigger 10:28, entry 10:30 -> refused
    assert r["status"] == "skip:after_1030"


def test_level_too_close_rejects():
    bars = OR + [(100.9, 101.1, 100.9, 101.10), (101.1, 101.2, 101.1, 101.15), (101.15, 101.2, 101.1, 101.2)]
    r = simulate(mkday(bars, prior_high=101.30), p(level=True))   # 0.15 ahead < 1.5 x 0.30
    assert r["status"] == "skip:level_too_close"
    r = simulate(mkday(bars, prior_high=102.0), p(level=True))
    assert r["status"] == "trade"


def test_body_filter_restricts_side():
    bear_or = [(100.9, 101, 100, 100.8)] + [(100.5, 101, 100, 100.5)] * 3 + [(100.2, 100.3, 100, 100.05)]
    bars = bear_or + [(100.9, 101.1, 100.9, 101.10), (101.1, 101.2, 101.1, 101.15), (101.15, 101.2, 101.1, 101.2)]
    r = simulate(mkday(bars), p(body=True))
    assert r.get("side") != "long"
