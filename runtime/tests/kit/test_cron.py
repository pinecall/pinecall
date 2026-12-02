"""A cron: its five fields read or refused, and its ticks found on a zone's wall clock, DST included."""

import re
from datetime import UTC, datetime
from zoneinfo import ZoneInfo

import pytest

from runtime.kit import cron
from runtime.kit.cron import latest_at_or_before, next_after, parse

MADRID = ZoneInfo("Europe/Madrid")
BUENOS_AIRES = ZoneInfo("America/Argentina/Buenos_Aires")


def utc(text: str) -> datetime:
    """A moment in UTC, as `2026-12-04T10:00`."""
    return datetime.fromisoformat(text).replace(tzinfo=UTC)


def test_each_field_reads_stars_numbers_ranges_lists_and_steps() -> None:
    read = parse("*/15  9-17/4 1,15 * 1-5")
    assert read.expression == "*/15 9-17/4 1,15 * 1-5", "spaces between fields are one"
    assert read.minutes == {0, 15, 30, 45}
    assert read.hours == {9, 13, 17}
    assert read.days == {1, 15}
    assert read.months == set(range(1, 13))
    assert read.weekdays == {1, 2, 3, 4, 5}
    assert parse("0 0 * * 7").weekdays == parse("0 0 * * 0").weekdays == {0}, "7 and 0 are both Sunday"
    assert parse("0 0 * * 5-7").weekdays == {5, 6, 0}


@pytest.mark.parametrize(
    ("expression", "said"),
    [
        ("* * * *", "five fields"),
        ("* * * * * *", "five fields"),
        ("60 * * * *", "the minute is a number from 0 to 59"),
        ("* 24 * * *", "the hour is a number from 0 to 23"),
        ("* * 0 * *", "the day of the month is a number from 1 to 31"),
        ("* * * 13 *", "the month is a number from 1 to 12"),
        ("* * * * 8", "the weekday is a number from 0 to 7"),
        ("*/0 * * * *", "the minute is a number from 1"),
        ("5-1 * * * *", "runs backwards"),
        ("a * * * *", "not 'a'"),
        ("* * * JAN *", "not 'JAN'"),
        ("1/5 * * * *", "a minute step is taken over `*` or a range"),
        ("0 0 31 4 *", "would never run"),
        ("0 0 30,31 2 *", "would never run"),
    ],
)
def test_an_expression_that_does_not_read_is_refused_saying_why(expression: str, said: str) -> None:
    with pytest.raises(ValueError, match=re.escape(said)):
        parse(expression)


def test_the_31st_of_april_is_refused_but_with_a_weekday_named_it_runs_on_that_weekday() -> None:
    """Both day fields restricted: a day matches when either does, so some day always does."""
    fridays_or_31st = parse("0 0 31 4 5")
    assert next_after(fridays_or_31st, UTC, utc("2027-04-01T00:00")) == utc("2027-04-02T00:00")


def test_the_next_tick_crosses_a_month_and_a_year_and_the_latest_goes_back_across_them() -> None:
    first_of_the_month = parse("0 0 1 * *")
    assert next_after(first_of_the_month, UTC, utc("2026-01-31T12:00")) == utc("2026-02-01T00:00")
    assert next_after(first_of_the_month, UTC, utc("2026-12-31T23:59")) == utc("2027-01-01T00:00")
    assert latest_at_or_before(first_of_the_month, UTC, utc("2026-03-15T08:00")) == utc("2026-03-01T00:00")
    assert latest_at_or_before(first_of_the_month, UTC, utc("2026-01-01T00:00")) == utc("2026-01-01T00:00"), (
        "a tick at the very moment asked is at or before it"
    )
    assert next_after(first_of_the_month, UTC, utc("2026-01-01T00:00")) == utc("2026-02-01T00:00"), (
        "and is not after it"
    )
    leap_day = parse("0 12 29 2 *")
    assert next_after(leap_day, UTC, utc("2026-03-01T00:00")) == utc("2028-02-29T12:00")
    assert latest_at_or_before(leap_day, UTC, utc("2026-03-01T00:00")) == utc("2024-02-29T12:00")


def test_weekdays_and_dates_are_either_when_both_are_named_and_both_when_one_is_a_star() -> None:
    weekday_mornings = parse("30 9 * * 1-5")
    # 2026-12-04 is a Friday: past its 9:30, the next is Monday's.
    assert next_after(weekday_mornings, UTC, utc("2026-12-04T10:00")) == utc("2026-12-07T09:30")
    assert latest_at_or_before(weekday_mornings, UTC, utc("2026-12-06T23:00")) == utc("2026-12-04T09:30")
    the_13th_or_fridays = parse("0 0 13 * 5")
    assert next_after(the_13th_or_fridays, UTC, utc("2026-11-06T00:00")) == utc("2026-11-13T00:00")
    assert next_after(the_13th_or_fridays, UTC, utc("2026-11-13T00:00")) == utc("2026-11-20T00:00")
    assert next_after(the_13th_or_fridays, UTC, utc("2026-12-04T00:00")) == utc("2026-12-11T00:00")
    assert next_after(the_13th_or_fridays, UTC, utc("2026-12-11T00:00")) == utc("2026-12-13T00:00")
    # A field that starts with `*` is unrestricted (crontab(5)): odd days that are Mondays.
    odd_mondays = parse("0 0 */2 * 1")
    assert next_after(odd_mondays, UTC, utc("2026-12-01T00:00")) == utc("2026-12-07T00:00")
    assert next_after(odd_mondays, UTC, utc("2026-12-07T00:00")) == utc("2026-12-21T00:00")


def test_a_wall_time_the_spring_skips_never_ticks_in_madrid() -> None:
    """2026-03-29 goes from 01:59 to 03:00: 02:30 is no time that day, and the next is the day after's."""
    half_past_two = parse("30 2 * * *")
    assert next_after(half_past_two, MADRID, utc("2026-03-28T12:00")) == utc("2026-03-30T00:30")
    assert latest_at_or_before(half_past_two, MADRID, utc("2026-03-29T12:00")) == utc("2026-03-28T01:30")
    every_half_hour = parse("*/30 * * * *")
    ticks = [utc("2026-03-29T00:15")]
    for _ in range(3):
        ticks.append(next_after(every_half_hour, MADRID, ticks[-1]))
    assert ticks[1:] == [utc("2026-03-29T00:30"), utc("2026-03-29T01:00"), utc("2026-03-29T01:30")], (
        "01:30, then 03:00 and 03:30 summer time"
    )


def test_a_wall_time_the_autumn_passes_twice_ticks_once_in_madrid() -> None:
    """2026-10-25 goes from 02:59 back to 02:00: 02:30 ticks at its first passing alone."""
    half_past_two = parse("30 2 * * *")
    first = next_after(half_past_two, MADRID, utc("2026-10-24T12:00"))
    assert first == utc("2026-10-25T00:30")
    assert next_after(half_past_two, MADRID, first) == utc("2026-10-26T01:30"), "the second 02:30 is passed over"
    assert latest_at_or_before(half_past_two, MADRID, utc("2026-10-25T01:45")) == first
    every_half_hour = parse("*/30 * * * *")
    ticks = [utc("2026-10-24T23:45")]
    for _ in range(3):
        ticks.append(next_after(every_half_hour, MADRID, ticks[-1]))
    assert ticks[1:] == [utc("2026-10-25T00:00"), utc("2026-10-25T00:30"), utc("2026-10-25T02:00")], (
        "02:00 and 02:30 once, then 03:00 winter time"
    )


def test_buenos_aires_has_no_dst_and_its_wall_clock_is_three_hours_behind_all_year() -> None:
    morning = parse("30 9 * * *")
    assert next_after(morning, BUENOS_AIRES, utc("2026-01-15T00:00")) == utc("2026-01-15T12:30")
    assert next_after(morning, BUENOS_AIRES, utc("2026-07-15T00:00")) == utc("2026-07-15T12:30")
    assert latest_at_or_before(morning, BUENOS_AIRES, utc("2026-07-15T12:29")) == utc("2026-07-14T12:30")


def test_a_yearly_cron_is_found_without_walking_every_minute() -> None:
    """The search goes day by day: a cron that ticks once a year is found at once, both ways."""
    new_year = parse("0 0 1 1 *")
    assert next_after(new_year, MADRID, utc("2026-01-01T00:00")) == utc("2026-12-31T23:00")
    assert latest_at_or_before(new_year, MADRID, utc("2026-12-31T22:59")) == utc("2025-12-31T23:00")
    assert cron.LOOKED_FOR_DAYS > 8 * 366
