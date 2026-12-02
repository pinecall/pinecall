"""An app's schedules: the set its process says, and the box's tick that starts the run of each cron."""

import logging
import re
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, tzinfo

from sqlalchemy.ext.asyncio import AsyncSession

from runtime.actor import Scope
from runtime.enums import Env
from runtime.exceptions import PinecallError, ValidationError
from runtime.flows.models import FlowSchedule
from runtime.flows.repository import App, RunRepository, ScheduleRepository
from runtime.kit import cron as crons
from runtime.kit.crypto import random_id
from runtime.kit.time import now, parse_zone
from runtime.scoping import box_wide

logger = logging.getLogger(__name__)

# The schedules one app's env may hold.
MOST_SCHEDULES = 50
# A flow's name as a schedule names it.
A_FLOW = re.compile(r"^[a-z0-9][a-z0-9-]*$")
# What a run a tick started is keyed by: the tick, in UTC, to the second.
TICK_KEY = "cron:{tick}"
# The ticks a box that was down is said to have missed are counted up to this, and said as "this or more".
MOST_COUNTED = 1000


@dataclass(frozen=True, slots=True)
class ScheduleAsked:
    """One schedule an app's process asks for: the flow, and the cron it runs on."""

    flow: str
    cron: str


@dataclass(frozen=True, slots=True)
class Schedule:
    """One schedule as it stands: its flow, its cron and zone, the last tick dealt with and the next to come."""

    flow: str
    cron: str
    timezone: str | None
    last_tick: datetime | None
    next_tick: datetime


@dataclass(frozen=True, slots=True)
class Due:
    """The tick a schedule fires now, and how many before it, since the last one dealt with, never fired."""

    tick: datetime
    missed: int


# ── the set an app says ──


async def put_schedules(
    session: AsyncSession, app: App, timezone: str | None, asked: Sequence[ScheduleAsked]
) -> list[Schedule]:
    """Make the app's schedules in its env these, read in this zone (UTC when none); the set as it stands."""
    _zone_of(timezone)
    if len(asked) > MOST_SCHEDULES:
        raise ValidationError(f"an app has {MOST_SCHEDULES} schedules at most, and {len(asked)} were sent")
    pairs: list[tuple[str, str]] = []
    for one in asked:
        if not A_FLOW.match(one.flow):
            raise ValidationError(f"a schedule names its flow in lowercase words joined by dashes, not {one.flow!r}")
        cron = _cron_of(one)
        if (one.flow, cron.expression) in pairs:
            raise ValidationError(f"{one.flow} is scheduled on {cron.expression!r} twice")
        pairs.append((one.flow, cron.expression))
    await ScheduleRepository(session).put_set(app, timezone, pairs, now())
    return await list_schedules(session, app)


async def list_schedules(session: AsyncSession, app: App) -> list[Schedule]:
    """The app's schedules in its env, by flow and cron, with each one's next tick."""
    at = now()
    return [_standing_of(row, at) for row in await ScheduleRepository(session).list_of(app)]


# A hosted app removed takes its schedules: nothing of it would take their runs.
async def delete_schedules(session: AsyncSession, org: str, env: Env, app: str) -> int:
    """Delete every schedule of the app in the env; how many went."""
    return await ScheduleRepository(session).delete_of_app(App(Scope(org, env), app))


# ── the tick ──


# One pass of the box over every org's schedules, each row held by the gateway that ticks it. A tick
# fires once, at its latest: a box down for hours starts one run, not one per tick it missed. A
# schedule whose run still waits for a process (ready, held by none) skips its tick and still moves past
# it, so an app nobody runs keeps one run waiting, never a pile. The run's key is the tick: two gateways
# that both reached it start one run.
async def tick_schedules(session: AsyncSession, at: datetime) -> int:
    """Start the run of every schedule whose tick came; how many started."""
    started = 0
    with box_wide():
        for row in await ScheduleRepository(session).lease_all():
            if await _tick(session, row, at):
                started += 1
        await session.flush()
    return started


def find_due(cron: crons.Cron, zone: tzinfo, since: datetime, at: datetime) -> Due | None:
    """The latest tick at `at` or before it and after `since`, with how many came between; None when none did."""
    tick = crons.latest_at_or_before(cron, zone, at)
    if tick <= since:
        return None
    missed, passing = 0, crons.next_after(cron, zone, since)
    while passing < tick and missed < MOST_COUNTED:
        missed += 1
        passing = crons.next_after(cron, zone, passing)
    return Due(tick, missed)


def key_of(tick: datetime) -> str:
    """The key a tick's run is started under: `cron:2026-12-03T14:30:00Z`."""
    return TICK_KEY.format(tick=stamp_of(tick))


def stamp_of(tick: datetime) -> str:
    """A tick in UTC to the second, with its `Z`: what a run's key and input say it by."""
    return tick.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


async def _tick(session: AsyncSession, row: FlowSchedule, at: datetime) -> bool:
    try:
        cron, zone = crons.parse(row.cron), _zone_of(row.timezone)
    except (ValueError, PinecallError):
        logger.warning("flows: the schedule %r of %s on app %s cannot be read", row.cron, row.flow, row.app)
        return False
    due = find_due(cron, zone, row.last_tick or row.set_at, at)
    if due is None:
        return False
    app, stamp = App(Scope(row.org, row.env), row.app), stamp_of(due.tick)
    if due.missed:
        many = f"{due.missed} or more" if due.missed >= MOST_COUNTED else str(due.missed)
        logger.warning(
            "flows: %s of app %s missed %s ticks of %r; only the latest, %s, runs",
            row.flow,
            row.app,
            many,
            row.cron,
            stamp,
        )
    row.last_tick = due.tick
    runs = RunRepository(session)
    waiting = await runs.find_waiting_tick(app, row.flow, row.cron, at)
    if waiting is not None:
        logger.warning(
            "flows: the tick %s of %s on app %s was skipped: run %s of an earlier tick still waits for a process",
            stamp,
            row.flow,
            row.app,
            waiting.id,
        )
        return False
    given = {"at": stamp, "cron": row.cron}
    await runs.create_once(app, random_id("run_", 8), row.flow, key_of(due.tick), given, at)
    logger.info("flows: %s of app %s started for its tick %s", row.flow, row.app, stamp)
    return True


def _standing_of(row: FlowSchedule, at: datetime) -> Schedule:
    zone = _zone_of(row.timezone)
    following = crons.next_after(crons.parse(row.cron), zone, at)
    return Schedule(row.flow, row.cron, row.timezone, row.last_tick, following)


def _zone_of(timezone: str | None) -> tzinfo:
    return UTC if timezone is None else parse_zone(timezone)


def _cron_of(asked: ScheduleAsked) -> crons.Cron:
    try:
        return crons.parse(asked.cron)
    except ValueError as refused:
        raise ValidationError(f"the schedule of {asked.flow}: {refused}") from None
