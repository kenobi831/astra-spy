"""Breakout study: ablations, development vs holdout, walk-forward windows, bootstrap, stresses.
Run: python3 research/breakout_study.py <days.pkl>
"""
import os, sys, pickle, math
from dataclasses import replace
from datetime import date
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from astra.breakout import simulate, Params

HOLD_START, HOLD_END = date(2025, 12, 17), date(2026, 12, 16)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def run(days, p):
    return pd.DataFrame([simulate(d, p) for d in days])


def metrics(res, sessions):
    t = res[res.status == "trade"]
    n = len(t)
    if n == 0:
        return dict(n=0, coverage=0.0)
    r = t.r_net.values
    wins, losses = r[r > 0], r[r <= 0]
    eq = np.cumsum(r); dd = (np.maximum.accumulate(np.r_[0, eq])[1:] - eq).max()
    streak = cur = 0
    for x in r:
        cur = cur + 1 if x <= 0 else 0; streak = max(streak, cur)
    pf = wins.sum() / -losses.sum() if losses.sum() < 0 else np.inf
    return dict(n=n, coverage=n / sessions, win=float((r > 0).mean()), mean_r=float(r.mean()),
                median_r=float(np.median(r)), pf=float(pf),
                avg_win=float(wins.mean()) if len(wins) else np.nan,
                avg_loss=float(losses.mean()) if len(losses) else np.nan,
                max_dd_r=float(dd), max_losing_streak=int(streak),
                mean_net_usd=float(t.net.mean()), mfe_r=float(t.mfe_r.mean()), mae_r=float(t.mae_r.mean()),
                minutes=float(t.minutes.mean()),
                unresolved=int(res.status.str.startswith("unresolved").sum()))


def block_boot(res, days, reps=5000, block=10, seed=7):
    """Resample blocks of consecutive sessions; statistic = mean net R per trade."""
    by = {r.date: r.r_net for r in res[res.status == "trade"].itertuples()}
    seq = [(by.get(d.date, None)) for d in days]
    n = len(seq); nb = math.ceil(n / block)
    rng = np.random.default_rng(seed)
    stats = []
    for _ in range(reps):
        starts = rng.integers(0, n - block + 1, nb)
        vals = [x for s in starts for x in seq[s:s + block] if x is not None]
        if vals:
            stats.append(np.mean(vals))
    return float(np.percentile(stats, 2.5)), float(np.percentile(stats, 97.5))


def fmt(m):
    if m["n"] == 0:
        return "| 0 | - | - | - | - | - | - |"
    return (f"| {m['n']} | {m['win']*100:.0f}% | {m['mean_r']:+.3f} | {m['median_r']:+.3f} | "
            f"{m['pf']:.2f} | {m['max_dd_r']:.1f} | {m['max_losing_streak']} |")


HDR = "| Variant | Trades | Win | Mean R | Median R | PF | Max DD (R) | Losing streak |\n| --- | --- | --- | --- | --- | --- | --- | --- |"


def main(days):
    os.makedirs(OUT, exist_ok=True)
    dev = [d for d in days if d.date < HOLD_START]
    hold = [d for d in days if HOLD_START <= d.date <= HOLD_END]
    L = ["# Opening-range breakout study (SPY underlying, net of $0.01/share/side)\n",
         f"Data: Alpaca SIP 1-minute bars {days[0].date} to {days[-1].date}. Development: {dev[0].date} to {dev[-1].date} "
         f"({len(dev)} sessions). Holdout: {hold[0].date} to {hold[-1].date} ({len(hold)} sessions). "
         "Entry = open of the bar after confirmation (bar proxy). R = |entry - stop|. See docs/PREREGISTRATION.md.\n"]

    # 1. Ablation on development data
    L.append("## 1. Filters added one at a time (development period)\n")
    for orn in ("OR5", "OR15", "OR30"):
        plain = Params(or_name=orn, atr_band=False, rvol=False, body=False, vwap=False, level=False)
        full = Params(or_name=orn)
        rows = [("plain breakout", plain)]
        for f in ("atr_band", "rvol", "body", "vwap", "level"):
            rows.append((f"plain + {f}", replace(plain, **{f: True})))
        for f in ("atr_band", "rvol", "body", "vwap", "level"):
            rows.append((f"full - {f}", replace(full, **{f: False})))
        rows.append(("FULL", full))
        rows.append(("FULL + news strict", replace(full, news="strict")))
        L.append(f"### {orn}\n"); L.append(HDR)
        for name, p in rows:
            L.append(f"| {name} " + fmt(metrics(run(dev, p), len(dev))))
        L.append("")

    # 2. Primary and secondary: dev vs holdout, bootstrap
    L.append("## 2. Development vs untouched holdout\n")
    L.append("| Variant | Period " + HDR.split("\n")[0][len("| Variant "):] + " Boot 95% (mean R) |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    allres = {}
    variants = [("OR15 FULL (primary)", Params(or_name="OR15")), ("OR5 FULL", Params(or_name="OR5")),
                ("OR30 FULL", Params(or_name="OR30")), ("OR15 FULL + news strict", Params(or_name="OR15", news="strict"))]
    for name, p in variants:
        for per, ds in (("dev", dev), ("holdout", hold)):
            res = run(ds, p)
            allres[(name, per)] = res
            m = metrics(res, len(ds))
            b = block_boot(res, ds) if m["n"] >= 5 else (np.nan, np.nan)
            L.append(f"| {name} | {per} " + fmt(m)[1:] + f" {b[0]:+.3f} to {b[1]:+.3f} |")
    L.append("")

    # 3. Walk-forward windows (stability only)
    L.append("## 3. Rolling 6-month validation windows (OR15 FULL; nothing is fitted)\n")
    L.append("| Validation window | Trades | Win | Mean R |\n| --- | --- | --- | --- |")
    res = run(days, Params(or_name="OR15"))
    res["date"] = pd.to_datetime(res.date)
    for a, b in [("2023-07-01", "2023-12-31"), ("2024-01-01", "2024-06-30"), ("2024-07-01", "2024-12-31"),
                 ("2025-01-01", "2025-06-30"), ("2025-07-01", "2025-12-16"), ("2025-12-17", "2026-06-30"),
                 ("2026-07-01", "2026-12-16")]:
        t = res[(res.date >= a) & (res.date <= b) & (res.status == "trade")]
        tag = " (holdout)" if a >= "2025-12-17" else ""
        L.append(f"| {a} to {b}{tag} | {len(t)} | {(t.r_net > 0).mean()*100 if len(t) else 0:.0f}% | "
                 f"{t.r_net.mean() if len(t) else float('nan'):+.3f} |")
    L.append("")

    # 4. Stresses on the primary over all sessions up to holdout end
    L.append("## 4. Stress tests, OR15 FULL, development period\n")
    L.append(HDR)
    base = Params(or_name="OR15")
    stress = [("baseline", base), ("double costs ($0.02/side)", replace(base, cost_per_side=0.02)),
              ("60-second entry delay", replace(base, entry_delay_bars=1)),
              ("ATR band 0.08-0.50", replace(base, atr_lo=0.08, atr_hi=0.50)),
              ("ATR band 0.12-0.40", replace(base, atr_lo=0.12, atr_hi=0.40)),
              ("RVOL >= 1.10", replace(base, rvol_min=1.10)), ("RVOL >= 1.30", replace(base, rvol_min=1.30)),
              ("body >= 0.40", replace(base, body_min=0.40)), ("body >= 0.60", replace(base, body_min=0.60)),
              ("buffer 0.04W", replace(base, buf_frac=0.04)), ("buffer 0.06W", replace(base, buf_frac=0.06)),
              ("target 1.25R", replace(base, target_r=1.25)), ("target 1.75R", replace(base, target_r=1.75)),
              ("stop 0.10W", replace(base, stop_frac=0.10)), ("stop 0.20W", replace(base, stop_frac=0.20))]
    for name, p in stress:
        L.append(f"| {name} " + fmt(metrics(run(dev, p), len(dev))))
    r0 = allres[("OR15 FULL (primary)", "dev")]
    t0 = r0[r0.status == "trade"].sort_values("r_net")
    if len(t0) > 5:
        L.append(f"| remove 5 best trades | {len(t0)-5} | - | {t0.r_net.iloc[:-5].mean():+.3f} | - | - | - | - |")
    L.append("")

    # 5. Rejections and exits for the primary
    allp = pd.concat([allres[("OR15 FULL (primary)", "dev")], allres[("OR15 FULL (primary)", "holdout")]])
    L.append("## 5. OR15 FULL: where sessions drop out (dev + holdout)\n")
    L.append("| Status | Sessions |\n| --- | --- |")
    for k, v in allp.status.value_counts().items():
        L.append(f"| {k} | {v} |")
    tr = allp[allp.status == "trade"]
    L.append("\nExit reasons: " + ", ".join(f"{k} {v}" for k, v in tr.exit_reason.value_counts().items()) +
             f". Sides: {tr.side.value_counts().to_dict()}. Mean MFE {tr.mfe_r.mean():.2f}R, mean MAE {tr.mae_r.mean():.2f}R, mean hold {tr.minutes.mean():.1f} min.\n")
    allp.to_csv(os.path.join(OUT, "breakout_or15_full_all.csv"), index=False)

    # 6. Hurdles
    m_dev = metrics(allres[("OR15 FULL (primary)", "dev")], len(dev))
    m_h = metrics(allres[("OR15 FULL (primary)", "holdout")], len(hold))
    b = block_boot(allres[("OR15 FULL (primary)", "dev")], dev)
    st = metrics(run(dev, replace(base, cost_per_side=0.02, entry_delay_bars=1)), len(dev))
    L.append("## 6. Research hurdles, primary variant (OR15 FULL)\n")
    L.append("| Hurdle | Required | Result | Pass |\n| --- | --- | --- | --- |")
    L.append(f"| Out-of-sample trades | >= 200 | {m_h['n']} holdout ({m_dev['n']} development) | {'yes' if m_h['n'] >= 200 else 'no'} |")
    L.append(f"| Net profit factor (development) | >= 1.25 | {m_dev.get('pf', float('nan')):.2f} | {'yes' if m_dev.get('pf', 0) >= 1.25 else 'no'} |")
    L.append(f"| Lower 95% bootstrap bound, mean net R | > 0 | {b[0]:+.3f} | {'yes' if b[0] > 0 else 'no'} |")
    L.append(f"| Holdout mean net R | > 0 | {m_h.get('mean_r', float('nan')):+.3f} (n={m_h['n']}) | {'yes' if m_h.get('mean_r', -1) > 0 else 'no'} |")
    L.append(f"| Stressed expectancy (2x cost + 60 s delay) | > 0 | {st.get('mean_r', float('nan')):+.3f} | {'yes' if st.get('mean_r', -1) > 0 else 'no'} |")
    rep = "\n".join(L) + "\n"
    open(os.path.join(OUT, "breakout_report.md"), "w").write(rep)
    print(rep)


if __name__ == "__main__":
    main(pickle.load(open(sys.argv[1], "rb")))
