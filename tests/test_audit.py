"""The audit must reproduce the handoff's reference totals from the snapshot."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "audit"))
import audit


def test_reference_totals():
    rows = audit.run()
    timely = [r for r in rows if "correct" in r and "late" not in r["flags"]]
    s = audit.stats(timely)
    assert (s["w"], s["l"], s["signed"]) == (12, 6, 12.73)
    no23 = [r for r in timely if r["date"] != "2026-11-23"]
    assert audit.stats(no23)["signed"] == 7.02
    p62 = audit.stats([r for r in timely if r["prob"] == 0.62])
    assert (p62["w"], p62["l"], p62["signed"]) == (5, 1, 2.02)
    missing = [r["date"] for r in rows if r["status"] == "missing"]
    assert missing == ["2026-11-17", "2026-11-18", "2026-12-08", "2026-12-16"]
    assert [r["date"] for r in rows if r["status"] == "ungraded"] == ["2026-11-20"]


def test_early_close_bug_flagged():
    rows = {r["date"]: r for r in audit.run()}
    assert "prior_is_early_close" in rows["2026-11-30"]["flags"]
