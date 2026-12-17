"""Edge-case tests for the frozen rules required by the handoff:
late calls, +/-2-cent flats, exact gap thresholds, missing data, zero gap."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from astra.frozen import forecast, grade, utc

P = 700.0  # prior close used to build exact gaps


def at(gap_pct):
    return P * (1 + gap_pct / 100)


# --- setups and exact thresholds ---------------------------------------------
def test_C_at_exactly_040():
    f = forecast(705, P, at(0.40))          # prior RED
    assert f.setup == "C" and f.decision == "PUT"


def test_C_just_below_040_falls_to_M():
    f = forecast(705, P, at(0.3999))        # prior RED, gap up but < 0.40 -> M
    assert f.setup == "M" and f.direction == "GREEN" and f.score == 0.50


def test_A_requires_strictly_above_003():
    assert forecast(695, P, at(0.03)).setup == "M"
    assert forecast(695, P, at(0.0301)).setup == "A"


def test_B_requires_strictly_below_minus_003():
    assert forecast(705, P, at(-0.03)).setup == "M"
    assert forecast(705, P, at(-0.0301)).setup == "B"


def test_prior_equal_open_close_counts_red():
    f = forecast(P, P, at(0.5))
    assert f.setup == "C"


# --- scores -------------------------------------------------------------------
def test_scores_brief_agree_disagree_missing():
    assert forecast(695, P, at(0.2), "GREEN").score == 0.62
    assert forecast(695, P, at(0.2), "RED").score == 0.58
    assert forecast(695, P, at(0.2), None).score == 0.60


def test_M_uses_brief_then_gap_sign_then_abstains():
    assert forecast(695, P, at(-0.5), "RED").direction == "RED"   # prior GREEN gap down
    assert forecast(695, P, at(-0.5), "RED").score == 0.53
    assert forecast(695, P, at(-0.5)).direction == "RED"
    assert forecast(695, P, at(-0.5)).score == 0.50
    z = forecast(695, P, P)
    assert z.decision == "SKIP" and z.skip_reason == "M, zero gap, no brief"


def test_gap_is_unrounded():
    f = forecast(695, 696.1, 704.28)
    assert abs(f.gap_pct - 1.17512) < 1e-4 and f.setup == "A"


# --- timing -------------------------------------------------------------------
def test_late_call_is_void():
    assert forecast(695, P, at(0.2), logged_at_utc=utc(2026, 12, 18, 14, 30, 0)).skip_reason == "late"
    assert forecast(695, P, at(0.2), logged_at_utc=utc(2026, 12, 18, 14, 29, 59)).decision == "CALL"


def test_summer_time_cutoff():
    assert forecast(695, P, at(0.2), logged_at_utc=utc(2027, 6, 1, 13, 30, 0)).skip_reason == "late"


def test_print_bar_window():
    assert forecast(695, P, at(0.2), print_bar_minute=565).skip_reason == "no 09:10-09:20 print"
    assert forecast(695, P, at(0.2), print_bar_minute=545).skip_reason == "no 09:10-09:20 print"
    assert forecast(695, P, at(0.2), print_bar_minute=560).decision == "CALL"


def test_missing_inputs_skip():
    assert forecast(None, P, at(0.2)).decision == "SKIP"
    assert forecast(695, P, None).decision == "SKIP"


# --- grading ------------------------------------------------------------------
def test_flat_band_two_cents():
    f = forecast(695, P, at(0.2), "GREEN")
    assert grade(f, 700.00, 700.02)["status"] == "flat"
    assert grade(f, 700.00, 699.98)["status"] == "flat"
    assert grade(f, 700.00, 700.03)["result"] == "GREEN"
    assert grade(f, 700.00, 699.97)["result"] == "RED"


def test_float_noise_does_not_flip_cents():
    f = forecast(695, P, at(0.2), "GREEN")
    assert grade(f, 691.90, 691.85)["move_cents"] == -5


def test_brier_and_signed_move():
    f = forecast(695, P, at(0.2), "GREEN")      # CALL 0.62
    g = grade(f, 704.90, 706.72)
    assert g["correct"] and g["brier"] == 0.1444 and g["signed_move"] == 1.82
    g = grade(f, 725.86, 723.15)
    assert not g["correct"] and g["brier"] == 0.3844 and g["signed_move"] == -2.71


def test_skip_is_recorded_not_scored():
    g = grade(forecast(695, P, P), 700, 701)
    assert g["status"] == "skip" and "correct" not in g


def test_pending_until_next_bar():
    assert grade(forecast(695, P, at(0.2)), 700, 701, next_bar_exists=False)["status"] == "pending"


# --- legacy replay: Dec 17 matches the legacy call ------------------------------
def test_dec17_replay():
    f = forecast(691.90, 696.10, 704.28, "GREEN")
    assert (f.decision, f.setup, f.score) == ("CALL", "A", 0.62)
