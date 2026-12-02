"""A cron expression: its five fields read, and its ticks found on a zone's wall clock."""

import calendar
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta, tzinfo

# minute, hour, day of the month, month, day of the week; each field's lowest and highest value.
FIELDS = (("minute", 0, 59), ("hour", 0, 23), ("day of the month", 1, 31), ("month", 1, 12), ("weekday", 0, 7))
# The longest a tick is looked for: a 29th of February comes within eight years, 2100 being no leap year.
LOOKED_FOR_DAYS = 9 * 366
# The days a month may have, February's in a leap year.
LONGEST_MONTHS = {month: calendar.monthrange(2028, month)[1] for month in range(1, 13)}


@dataclass(frozen=True, slots=True)
class Cron:
    """The five fields of an expression, each as the values it allows, and which of the two day fields are `*`."""

    expression: str
    minutes: frozenset[int]
    hours: frozenset[int]
    days: frozenset[int]
    months: frozenset[int]
    # 0 is Sunday; a 7 is read as 0.
    weekdays: frozenset[int]
    any_day: bool
    any_weekday: bool

    # crontab(5): "If both fields are restricted (i.e., don't start with *), the command will be run when
    # either field matches the current time"; when one of them starts with `*`, the other alone decides.
    def matches_day(self, day: date) -> bool:
        """Whether a tick may fall on this day."""
        if day.month not in self.months:
            return False
        by_date, by_weekday = day.day in self.days, day.isoweekday() % 7 in self.weekdays
        if self.any_day or self.any_weekday:
            return by_date and by_weekday
        return by_date or by_weekday

    def times(self) -> list[time]:
        """The wall times of a day a tick falls at, in order."""
        return [time(hour, minute) for hour in sorted(self.hours) for minute in sorted(self.minutes)]


def parse(expression: str) -> Cron:
    """The expression read: five fields of `*`, numbers, ranges `a-b`, lists `a,b` and steps `*/n`, `a-b/n`."""
    fields = expression.split()
    if len(fields) != len(FIELDS):
        raise ValueError(
            f"a cron has five fields (minute hour day month weekday), and {expression!r} has {len(fields)}"
        )
    minutes, hours, days, months, weekdays = (
        _read_field(field, name, low, high) for field, (name, low, high) in zip(fields, FIELDS, strict=True)
    )
    cron = Cron(
        expression=" ".join(fields),
        minutes=minutes,
        hours=hours,
        days=days,
        months=months,
        weekdays=frozenset(day % 7 for day in weekdays),
        any_day=fields[2].startswith("*"),
        any_weekday=fields[4].startswith("*"),
    )
    if not _falls_on_some_day(cron):
        raise ValueError(f"{expression!r} names a day no month has: it would never run")
    return cron


def next_after(cron: Cron, zone: tzinfo, at: datetime) -> datetime:
    """The first tick after `at`, in UTC."""
    for tick in _ticks(cron, zone, at, forward=True):
        if tick > at:
            return tick
    raise ValueError(f"{cron.expression!r} has no tick within {LOOKED_FOR_DAYS} days of {at.isoformat()}")


def latest_at_or_before(cron: Cron, zone: tzinfo, at: datetime) -> datetime:
    """The last tick at `at` or before it, in UTC."""
    for tick in _ticks(cron, zone, at, forward=False):
        if tick <= at:
            return tick
    raise ValueError(f"{cron.expression!r} has no tick within {LOOKED_FOR_DAYS} days of {at.isoformat()}")


# Each tick is a wall time of the zone. One the clock skips (spring forward) does not exist and never
# ticks; one the clock goes through twice (fall back) ticks once, at its first passing (fold 0). The
# caller compares in UTC, so a tick of the day that is already past, or not yet come, is passed over.
def _ticks(cron: Cron, zone: tzinfo, at: datetime, *, forward: bool) -> Iterator[datetime]:
    start = at.astimezone(zone).date()
    step = timedelta(days=1 if forward else -1)
    times = cron.times() if forward else cron.times()[::-1]
    for offset in range(LOOKED_FOR_DAYS):
        day = start + step * offset
        if not cron.matches_day(day):
            continue
        for wall in times:
            tick = _on_the_clock(datetime.combine(day, wall), zone)
            if tick is not None:
                yield tick


def _on_the_clock(wall: datetime, zone: tzinfo) -> datetime | None:
    placed = wall.replace(tzinfo=zone, fold=0)
    moment = placed.astimezone(UTC)
    if moment.astimezone(zone).replace(tzinfo=None) != wall:
        return None
    return moment


def _read_field(field: str, name: str, low: int, high: int) -> frozenset[int]:
    allowed: set[int] = set()
    for item in field.split(","):
        allowed |= _read_item(item, name, low, high)
    return frozenset(allowed)


def _read_item(item: str, name: str, low: int, high: int) -> set[int]:
    span, _, every = item.partition("/")
    step = _number(every, name, 1, high - low + 1) if every else 1
    if span == "*":
        first, last = low, high
    elif "-" in span:
        before, _, after = span.partition("-")
        first, last = _number(before, name, low, high), _number(after, name, low, high)
        if first > last:
            raise ValueError(f"the {name} range {span!r} runs backwards")
    elif every:
        raise ValueError(f"a {name} step is taken over `*` or a range `a-b`, not over {span!r}")
    else:
        first = last = _number(span, name, low, high)
    return set(range(first, last + 1, step))


def _number(word: str, name: str, low: int, high: int) -> int:
    if not word.isdigit():
        raise ValueError(f"the {name} is a number from {low} to {high}, not {word!r}")
    value = int(word)
    if not low <= value <= high:
        raise ValueError(f"the {name} is a number from {low} to {high}, not {value}")
    return value


# Restricted to dates alone (the weekday a `*`), a cron may name only days no month has: the 31st of
# April, the 30th of February. A weekday restricted too always falls on some day: either matches.
def _falls_on_some_day(cron: Cron) -> bool:
    if not cron.any_day and not cron.any_weekday:
        return True
    return any(day <= LONGEST_MONTHS[month] for month in cron.months for day in cron.days)
