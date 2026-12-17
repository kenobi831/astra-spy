"""ASTRA SPY v1.0 - section 2 audit of the legacy first-candle record.

Reads only the dated read-only ledger snapshot and audit/external_closes.csv.
Writes audit/reconciliation.md and audit/reconciliation.csv. Never writes the ledger.
Run:  python3 audit/audit.py   (ASTRA_SNAPSHOT=<dir> to use another snapshot)
"""
import csv, json, math, os, sys
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP = os.environ.get("ASTRA_SNAPSHOT", os.path.join(ROOT, "snapshots/2026-12-17/ledger"))
START, END = date(2026, 11, 13), date(2026, 12, 17)
HOLIDAYS = {date(2026, 11, 26): "Thanksgiving"}
EARLY_CLOSE = {date(2026, 11, 27): "13:00 ET close (day after Thanksgiving)"}
CLOSE_TOL = 0.25  # $ difference vs external close treated as feed/auction noise


def cents(x):
    return int(round(x * 100))


def classify(open_, close_):
    """Integer-cent grade: >+2c GREEN, <-2c RED, else FLAT."""
    m = cents(close_) - cents(open_)
    return "GREEN" if m > 2 else "RED" if m < -2 else "FLAT"


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def version_of(d):
    if d < date(2026, 12, 16):
        return "legacy-v0"
    if d <= date(2026, 12, 17):
        return "legacy-v0b (Dec 16 prompt edit, content unrecorded)"
    return "legacy-v1 (learning loop)"


def is_late(rec):
    t = rec.get("fc_logged_at") or ""
    # 9:30 ET = 14:30 UTC in Nov/Dec (EST)
    return bool(t) and t[11:16] >= "14:30"


def load():
    calls = {r["id"]: r["data"] for r in json.load(open(os.path.join(SNAP, "calls.json")))}
    ext = {}
    with open(os.path.join(ROOT, "audit/external_closes.csv")) as f:
        for r in csv.DictReader(f):
            ext[date.fromisoformat(r["date"])] = (float(r["spy_close"]), r["source"])
    return calls, ext


def prev_session(d):
    p = d - timedelta(days=1)
    while p.weekday() >= 5 or p in HOLIDAYS:
        p -= timedelta(days=1)
    return p


def run():
    calls, ext = load()
    rows = []
    d = START
    while d <= END:
        if d.weekday() < 5 and d not in HOLIDAYS:
            rec = calls.get(d.isoformat(), {})
            r = {"date": d.isoformat(), "version": version_of(d), "flags": []}
            if d in EARLY_CLOSE:
                r["flags"].append("early_close_day")
            if "fc_call" not in rec:
                r["status"] = "missing"
            else:
                r.update(call=rec["fc_call"], prob=rec.get("fc_prob"), setup=rec.get("fc_setup"),
                         source=rec.get("fc_source"), gap_seen=rec.get("fc_gap_pct"),
                         prev_close_ledger=rec.get("fc_prev_close"), brief=rec.get("call"))
                late = is_late(rec)
                web = rec.get("fc_source") == "web"
                if late:
                    r["flags"].append("late")
                if web:
                    r["flags"].append("web_derived_input")
                if rec.get("fc_open") is None or rec.get("fc_close") is None:
                    r["status"] = "ungraded"
                else:
                    o, c = rec["fc_open"], rec["fc_close"]
                    res = classify(o, c)
                    r.update(open=o, close=c, move_cents=cents(c) - cents(o), result=res,
                             ledger_result=rec.get("fc_result"))
                    if res != rec.get("fc_result"):
                        r["flags"].append("grade_mismatch")
                    if "screenshot" in (rec.get("fc_grade_note") or "").lower():
                        r["flags"].append("graded_by_eye")
                    if res == "FLAT":
                        r["status"] = "flat"
                    else:
                        r["correct"] = res == rec["fc_call"]
                        p = rec["fc_prob"]
                        r["brier"] = round((1 - p) ** 2 if r["correct"] else p ** 2, 4)
                        r["signed_move"] = round((c - o) * (1 if rec["fc_call"] == "GREEN" else -1), 2)
                        r["status"] = "late" if late else ("web" if web else "clean")
                pd = prev_session(d)
                if pd in ext and rec.get("fc_prev_close") is not None:
                    diff = round(rec["fc_prev_close"] - ext[pd][0], 2)
                    r["prev_close_external"] = ext[pd][0]
                    r["prev_close_diff"] = diff
                    if abs(diff) > CLOSE_TOL:
                        r["flags"].append("prev_close_mismatch")
                    if pd in EARLY_CLOSE:
                        r["flags"].append("prior_is_early_close")
                    if rec.get("fc_indicated") is not None:
                        g = 100 * (rec["fc_indicated"] / ext[pd][0] - 1)
                        r["gap_recomputed_ext"] = round(g, 3)
            rows.append(r)
        d += timedelta(days=1)
    return rows


def stats(sample):
    n = len(sample)
    w = sum(r["correct"] for r in sample)
    lo, hi = wilson(w, n)
    return dict(n=n, w=w, l=n - w, hit=w / n if n else float("nan"), lo=lo, hi=hi,
                brier=sum(r["brier"] for r in sample) / n if n else float("nan"),
                signed=round(sum(r["signed_move"] for r in sample), 2))


def fmt(s):
    return (f"{s['w']}-{s['l']} ({s['hit']*100:.1f}%, 95% CI {s['lo']*100:.0f}-{s['hi']*100:.0f}%), "
            f"Brier {s['brier']:.4f}, signed SPY move {s['signed']:+.2f}")


def report(rows):
    scored = [r for r in rows if "correct" in r]
    timely = [r for r in scored if "late" not in r["flags"]]
    no23 = [r for r in timely if r["date"] != "2026-11-23"]
    clean = [r for r in timely if "web_derived_input" not in r["flags"]]
    p62 = [r for r in timely if r.get("prob") == 0.62]
    L = []
    L.append("# Audit and reconciliation: legacy first-candle record\n")
    L.append("Source: ledger snapshot 2026-12-17 (read-only) plus `external_closes.csv`. "
             "Grades recomputed in integer cents (>+2c GREEN, <-2c RED, else FLAT). "
             "Reference totals in the handoff are checked, not assumed.\n")
    L.append("## Headline totals\n")
    L.append("| Sample | Result |\n| --- | --- |")
    L.append(f"| All graded (incl. late Nov 13) | {fmt(stats(scored))} |")
    L.append(f"| Timely (excl. late) | {fmt(stats(timely))} |")
    L.append(f"| Timely, excl. Nov 23 | {fmt(stats(no23))} |")
    L.append(f"| Timely, clean inputs only (no web-derived) | {fmt(stats(clean))} |")
    L.append(f"| Timely 0.62 calls | {fmt(stats(p62))} |")
    last8 = stats(timely[-8:]); last9 = stats(timely[-9:])
    L.append(f"| Last 8 graded | {last8['w']}-{last8['l']} |")
    L.append(f"| Last 9 graded | {last9['w']}-{last9['l']} |\n")
    L.append("Signed SPY move = (first-candle close - open) x +1 for a GREEN call, -1 for RED. "
             "It is the underlying move only, never option P&L.\n")
    # baselines on matched timely dates
    L.append("## Baselines on the same timely dates\n")
    L.append("| Forecast | Right-Wrong | Hit % |\n| --- | --- | --- |")
    def base(name, f):
        k = [r for r in timely if f(r) in ("GREEN", "RED")]
        w = sum(f(r) == r["result"] for r in k)
        L.append(f"| {name} | {w}-{len(k)-w} | {w/len(k)*100:.0f}% (n={len(k)}) |")
    base("Legacy model", lambda r: r["call"])
    base("Always GREEN", lambda r: "GREEN")
    base("Gap sign seen at 9:20", lambda r: "GREEN" if (r.get("gap_seen") or 0) > 0 else "RED" if (r.get("gap_seen") or 0) < 0 else None)
    base("Morning brief call", lambda r: r.get("brief"))
    L.append(f"\nConstant 50% forecast Brier = 0.2500. The brief is an input to the legacy model, so agreement with it is not independent evidence.\n")
    # setups
    L.append("## By setup (timely)\n")
    L.append("| Setup | Right-Wrong | Signed move |\n| --- | --- | --- |")
    for s in "ABCM":
        k = [r for r in timely if r["setup"] == s]
        if k:
            st = stats(k)
            L.append(f"| {s} | {st['w']}-{st['l']} | {st['signed']:+.2f} |")
    L.append("")
    # coverage
    L.append("## Coverage of eligible sessions\n")
    cnt = {}
    for r in rows:
        cnt[r["status"]] = cnt.get(r["status"], 0) + 1
    L.append(f"Eligible sessions {START} to {END}: {len(rows)} (Nov 26 holiday excluded; Nov 27 early close kept and flagged).\n")
    L.append("| Status | Count | Dates |\n| --- | --- | --- |")
    for k in ("clean", "web", "late", "flat", "ungraded", "missing"):
        ds = [r["date"][5:] for r in rows if r["status"] == k]
        L.append(f"| {k} | {len(ds)} | {', '.join(ds)} |")
    L.append("")
    # per-day reconciliation
    L.append("## Per-day reconciliation\n")
    L.append("| Date | Ver | Status | Setup | Call | Result | Move (c) | Prev close ledger / external (diff) | Flags |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in reversed(rows):
        pc = ""
        if "prev_close_external" in r:
            pc = f"{r['prev_close_ledger']} / {r['prev_close_external']} ({r['prev_close_diff']:+.2f})"
        L.append(f"| {r['date']} | {r['version'].split(' ')[0]} | {r['status']} | {r.get('setup','')} | "
                 f"{r.get('call','')} {r.get('prob','') or ''} | {r.get('result','')} | {r.get('move_cents','')} | {pc} | {', '.join(r['flags'])} |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    rows = run()
    out = os.path.join(ROOT, "audit")
    open(os.path.join(out, "reconciliation.md"), "w").write(report(rows))
    keys = sorted({k for r in rows for k in r})
    with open(os.path.join(out, "reconciliation.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({**r, "flags": ";".join(r["flags"])})
    print(report(rows))
