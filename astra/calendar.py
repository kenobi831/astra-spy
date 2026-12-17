"""NYSE 13:00 ET early closes in the data range (2021-06 .. 2027).

Source: NYSE holiday/early-close schedules; cross-checked against the data: these days have the
lowest share of regular-session volume after 13:00 ET in 2021-06..2026-12 (except one ordinary day,
2025-07-16, which is not an early close). Full holidays are simply absent from the data.
"""
from datetime import date

EARLY_CLOSE = {
    date(2021, 11, 26), date(2022, 11, 25), date(2023, 7, 3), date(2023, 11, 24),
    date(2024, 7, 3), date(2024, 11, 29), date(2024, 12, 24), date(2025, 7, 3),
    date(2025, 11, 28), date(2025, 12, 24), date(2026, 11, 27), date(2026, 12, 24),
    date(2027, 11, 26),
}


def close_minute(d):
    """Minute index of the scheduled close (exclusive bound on bar start)."""
    return 780 if d in EARLY_CLOSE else 960
