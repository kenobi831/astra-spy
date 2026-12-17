"""ASTRA v1.0 frozen first-candle rules (variant fc-frozen).

Pure functions mirroring tasks/astra-forecast-0621.txt and tasks/astra-grade-0638.txt.
The scheduled tasks are the production path; this module is the reference used by
tests and by any replay over historical bars. Change nothing here without a new version.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional
from zoneinfo import ZoneInfo

VERSION = "astra-v1.0"
VARIANT = "fc-frozen"
ET = ZoneInfo("America/New_York")


@dataclass(frozen=True)
class Forecast:
    decision: str            # CALL | PUT | SKIP
    direction: Optional[str]  # GREEN | RED | None
    score: Optional[float]
    setup: Optional[str]
    skip_reason: Optional[str]
    gap_pct: Optional[float]


def skip(reason, gap=None):
    return Forecast("SKIP", None, None, None, reason, gap)


def forecast(prior_open, prior_close, print_price, brief=None, logged_at_utc=None,
             print_bar_minute=None):
    """Apply the frozen rules. brief is 'GREEN', 'RED' or None.

    print_bar_minute: ET minutes after midnight of the bar the print came from (550..560 allowed).
    logged_at_utc: aware datetime of the durable write; at or after 09:30 ET voids the forecast.
    """
    if print_bar_minute is not None and not (550 <= print_bar_minute <= 560):
        return skip("no 09:10-09:20 print")
    if prior_open is None or prior_close is None or print_price is None:
        return skip("missing input")
    if logged_at_utc is not None:
        t = logged_at_utc.astimezone(ET)
        if (t.hour, t.minute) >= (9, 30):
            return skip("late")
    if brief not in ("GREEN", "RED"):
        brief = None
    prior = "GREEN" if prior_close > prior_open else "RED"
    gap = 100.0 * (print_price / prior_close - 1.0)  # unrounded
    if prior == "RED" and gap >= 0.40:
        setup, d = "C", "RED"
    elif prior == "GREEN" and gap > 0.03:
        setup, d = "A", "GREEN"
    elif prior == "RED" and gap < -0.03:
        setup, d = "B", "RED"
    else:
        setup = "M"
        if brief:
            d = brief
        elif gap > 0:
            d = "GREEN"
        elif gap < 0:
            d = "RED"
        else:
            return skip("M, zero gap, no brief", gap)
    if setup == "M":
        score = 0.53 if brief else 0.50
    else:
        score = 0.60 + (0.02 if brief == d else -0.02 if brief else 0.0)
    score = round(score, 2)
    return Forecast("CALL" if d == "GREEN" else "PUT", d, score, setup, None, gap)


def cents(x):
    return int(round(x * 100))


def grade(fc: Forecast, bar_open, bar_close, next_bar_exists=True):
    """Grade against the completed 09:30 bar in integer cents."""
    if not next_bar_exists:
        return {"status": "pending"}
    move = cents(bar_close) - cents(bar_open)
    result = "GREEN" if move > 2 else "RED" if move < -2 else "FLAT"
    out = {"move_cents": move, "result": result}
    if fc.decision == "SKIP":
        return {**out, "status": "skip"}
    if result == "FLAT":
        return {**out, "status": "flat", "correct": None, "brier": None, "signed_move": None}
    ok = fc.direction == result
    brier = round((1 - fc.score) ** 2 if ok else fc.score ** 2, 4)
    signed = round(move / 100 * (1 if fc.direction == "GREEN" else -1), 2)
    return {**out, "status": "scored", "correct": ok, "brier": brier, "signed_move": signed}


def utc(y, mo, d, h, mi, s=0):
    return datetime(y, mo, d, h, mi, s, tzinfo=timezone.utc)
