"""The sliding-window estimate that replaced a bare per-window count.

A fixed window alone lets a caller spend a full limit at the very end of one
window and a full limit again the instant the next one opens -- up to 2x the
configured rate across the boundary. `sliding_estimate` is the fix: it is a
pure function so this is checked without a database.
"""

from __future__ import annotations

from boobs_api.limits import sliding_estimate


def test_a_caller_who_just_filled_the_previous_window_is_still_judged_for_it() -> None:
    """Right at the boundary (elapsed=0), the previous window counts in full.

    Without this, a caller who used all 3 hits of a limit=3 window at its
    last instant could use 3 more at the first instant of the next one --
    exactly the 2x-at-the-boundary case the ponytail comment named.
    """
    window_start = 1_000
    seconds = 60
    estimate = sliding_estimate(
        previous_hits=3, current_hits=1, window_start=window_start, seconds=seconds, now=1_000.0
    )
    assert estimate == 4


def test_a_filled_window_ages_out_by_the_time_the_next_one_ends() -> None:
    """Halfway into the current window, the previous one counts for half."""
    window_start = 1_000
    seconds = 60
    estimate = sliding_estimate(
        previous_hits=3, current_hits=0, window_start=window_start, seconds=seconds, now=1_030.0
    )
    assert estimate == 1.5


def test_a_fresh_bucket_with_no_previous_window_is_judged_on_its_own_count() -> None:
    estimate = sliding_estimate(
        previous_hits=0, current_hits=2, window_start=1_000, seconds=60, now=1_015.0
    )
    assert estimate == 2


def test_elapsed_is_clamped_so_clock_skew_cannot_zero_out_the_previous_window() -> None:
    before_window_start = sliding_estimate(
        previous_hits=3, current_hits=0, window_start=1_000, seconds=60, now=999.0
    )
    assert before_window_start == 3

    past_the_window = sliding_estimate(
        previous_hits=3, current_hits=0, window_start=1_000, seconds=60, now=1_200.0
    )
    assert past_the_window == 0
