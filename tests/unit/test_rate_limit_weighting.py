"""The sliding-window approximation in `boobs_api.limits.weighted_count`.

A caller at a window boundary must not get the configured limit twice just
because the clock rolled into a new row. Without this weighting, a hit at
elapsed=0 counts only itself -- the previous window's hits are invisible --
which is exactly the 2x-at-the-boundary gap `limits.py` used to carry.
"""

from __future__ import annotations

from boobs_api.limits import weighted_count


def test_previous_window_counts_fully_right_at_the_boundary() -> None:
    assert weighted_count(hits=1, previous_hits=5, elapsed=0, seconds=60) == 6


def test_previous_window_is_invisible_once_it_has_fully_elapsed() -> None:
    assert weighted_count(hits=1, previous_hits=5, elapsed=60, seconds=60) == 1


def test_previous_window_is_weighted_by_remaining_overlap() -> None:
    assert weighted_count(hits=1, previous_hits=4, elapsed=30, seconds=60) == 3


def test_a_caller_cannot_spend_the_full_limit_twice_across_a_boundary() -> None:
    """A caller who filled a 5-hit limit in the previous window and then hits
    again right at the boundary must already read as over the limit, not as
    a fresh budget of 5."""
    limit = 5
    assert weighted_count(hits=1, previous_hits=limit, elapsed=0, seconds=60) > limit
