"""An app's schedules: the set replaced whole, what is refused, and the tick that starts each cron's run once."""

import re
import secrets
from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from runtime.actor import Scope
from runtime.enums import Env, RunStatus
from runtime.exceptions import ValidationError
from runtime.flows.models import FlowRun, FlowSchedule
from runtime.flows.repository import App, RunRepository
from runtime.flows.service import schedules
from runtime.flows.service.schedules import Due, ScheduleAsked, find_due, key_of
from runtime.kit import cron as crons
from runtime.kit.time import now
from tests.conftest import Tenant, needs_the_database

# The gateways of the suite tick every schedule as production's do, at the real hour: each test reads what
# came of a pass, which is the same whichever pass made it, and its cron ticks once a day, at 00:00 UTC.
DAILY = "0 0 * * *"
FLOW = "follow-up"


def utc(text: str) -> datetime:
    """A moment in UTC, as `2026-12-04T10:00`."""
    return datetime.fromisoformat(text).replace(tzinfo=UTC)


def an_app(tenant: Tenant) -> App:
    """The tenant's app in the sandbox."""
    return App(Scope(tenant.org, Env.sandbox), "brightside")


# ── what is due ──


def test_the_latest_tick_after_the_last_one_is_due_with_how_many_were_missed() -> None:
    every_quarter = crons.parse("*/15 * * * *")
    assert find_due(every_quarter, UTC, utc("2026-12-03T14:30"), utc("2026-12-03T14:44")) is None
    assert find_due(every_quarter, UTC, utc("2026-12-03T14:30"), utc("2026-12-03T14:45")) == Due(
        utc("2026-12-03T14:45"), 0
    )
    assert find_due(every_quarter, UTC, utc("2026-12-03T14:30"), utc("2026-12-03T17:50")) == Due(
        utc("2026-12-03T17:45"), 12
    ), "a box down three hours starts the latest tick's run alone"
    assert find_due(every_quarter, UTC, utc("2026-12-03T14:31"), utc("2026-12-03T14:40")) is None, (
        "a schedule set at 14:31 never fires for 14:30"
    )


def test_a_ticks_key_is_its_moment_in_utc_to_the_second() -> None:
    assert key_of(datetime(2026, 12, 3, 11, 30, 0, 999, tzinfo=UTC)) == "cron:2026-12-03T11:30:00Z"
    in_buenos_aires = datetime(2026, 12, 3, 11, 30, tzinfo=ZoneInfo("America/Argentina/Buenos_Aires"))
    assert key_of(in_buenos_aires) == "cron:2026-12-03T14:30:00Z"


# ── the set an app says ──


@needs_the_database
async def test_a_set_replaces_the_one_before_and_a_schedule_kept_keeps_its_last_tick(
    sessions: async_sessionmaker[AsyncSession], tenant: Tenant
) -> None:
    app = an_app(tenant)
    zone = "America/Argentina/Buenos_Aires"
    first = [ScheduleAsked(FLOW, "*/15 * * * *"), ScheduleAsked("digest", "30 9 * * 1-5")]
    async with sessions.begin() as session:
        put = await schedules.put_schedules(session, app, zone, first)
    assert [(one.flow, one.cron, one.timezone, one.last_tick) for one in put] == [
        ("digest", "30 9 * * 1-5", zone, None),
        (FLOW, "*/15 * * * *", zone, None),
    ]
    assert (put[0].next_tick.astimezone(UTC).hour, put[0].next_tick.minute) == (12, 30), "9:30 in Buenos Aires"
    ticked = utc("2026-12-03T14:30")
    async with sessions.begin() as session:
        await session.execute(
            update(FlowSchedule)
            .where(FlowSchedule.org == tenant.org, FlowSchedule.flow == FLOW)
            .values(last_tick=ticked)
        )
    second = [ScheduleAsked(FLOW, "*/15  * * * *"), ScheduleAsked("nightly", "0 3 * * *")]
    async with sessions.begin() as session:
        put = await schedules.put_schedules(session, app, None, second)
    assert [(one.flow, one.cron, one.timezone, one.last_tick) for one in put] == [
        (FLOW, "*/15 * * * *", None, ticked),
        ("nightly", "0 3 * * *", None, None),
    ], "digest went, follow-up kept its last tick and took the new zone"
    async with sessions.begin() as session:
        assert await schedules.put_schedules(session, app, None, []) == []
        assert await schedules.list_schedules(session, app) == []


@needs_the_database
@pytest.mark.parametrize(
    ("timezone", "asked", "said"),
    [
        ("Mars/Olympus", [ScheduleAsked(FLOW, DAILY)], "not an IANA time zone"),
        (None, [ScheduleAsked("Follow_up", DAILY)], "lowercase words joined by dashes, not 'Follow_up'"),
        (None, [ScheduleAsked(FLOW, "*/15 * * *")], "the schedule of follow-up: a cron has five fields"),
        (None, [ScheduleAsked(FLOW, "0 0 31 2 *")], "would never run"),
        (None, [ScheduleAsked(FLOW, DAILY), ScheduleAsked(FLOW, "0  0 * * *")], "scheduled on '0 0 * * *' twice"),
        (None, [ScheduleAsked(f"flow-{n}", DAILY) for n in range(51)], "50 schedules at most, and 51 were sent"),
    ],
)
async def test_a_set_that_breaks_a_rule_is_refused_whole_saying_which(
    sessions: async_sessionmaker[AsyncSession],
    tenant: Tenant,
    timezone: str | None,
    asked: list[ScheduleAsked],
    said: str,
) -> None:
    app = an_app(tenant)
    async with sessions.begin() as session:
        await schedules.put_schedules(session, app, None, [ScheduleAsked("kept", DAILY)])
    async with sessions.begin() as session:
        with pytest.raises(ValidationError, match=re.escape(said)):
            await schedules.put_schedules(session, app, timezone, asked)
    async with sessions.begin() as session:
        assert [one.flow for one in await schedules.list_schedules(session, app)] == ["kept"]


# ── the tick ──


async def set_since(sessions: async_sessionmaker[AsyncSession], tenant: Tenant, since: datetime) -> None:
    """Make the tenant's schedules set at `since`, as if the app said them then."""
    async with sessions.begin() as session:
        await session.execute(update(FlowSchedule).where(FlowSchedule.org == tenant.org).values(set_at=since))


async def runs_of(sessions: async_sessionmaker[AsyncSession], tenant: Tenant) -> list[FlowRun]:
    """The tenant's runs, oldest first."""
    async with sessions.begin() as session:
        found = await session.execute(select(FlowRun).where(FlowRun.org == tenant.org).order_by(FlowRun.started_at))
        return list(found.scalars())


async def tick(sessions: async_sessionmaker[AsyncSession]) -> None:
    """One pass of the box, now."""
    async with sessions.begin() as session:
        await schedules.tick_schedules(session, now())


@needs_the_database
async def test_a_tick_starts_one_run_keyed_by_its_moment_and_a_second_pass_starts_none(
    sessions: async_sessionmaker[AsyncSession], tenant: Tenant
) -> None:
    async with sessions.begin() as session:
        await schedules.put_schedules(session, an_app(tenant), None, [ScheduleAsked(FLOW, DAILY)])
    await set_since(sessions, tenant, now() - timedelta(hours=25))
    await tick(sessions)
    await tick(sessions)
    midnight = crons.latest_at_or_before(crons.parse(DAILY), UTC, now())
    stamp = midnight.strftime("%Y-%m-%dT%H:%M:%SZ")
    (run,) = await runs_of(sessions, tenant)
    assert (run.app, run.flow, run.key, run.input, run.status) == (
        "brightside",
        FLOW,
        f"cron:{stamp}",
        {"at": stamp, "cron": DAILY},
        RunStatus.ready,
    )
    async with sessions.begin() as session:
        (standing,) = await schedules.list_schedules(session, an_app(tenant))
    assert standing.last_tick == midnight
    assert standing.next_tick == midnight + timedelta(days=1)


@needs_the_database
async def test_a_box_down_for_days_starts_the_latest_tick_alone(
    sessions: async_sessionmaker[AsyncSession], tenant: Tenant
) -> None:
    async with sessions.begin() as session:
        await schedules.put_schedules(session, an_app(tenant), None, [ScheduleAsked(FLOW, DAILY)])
    await set_since(sessions, tenant, now() - timedelta(days=4))
    await tick(sessions)
    midnight = crons.latest_at_or_before(crons.parse(DAILY), UTC, now())
    assert [run.key for run in await runs_of(sessions, tenant)] == [key_of(midnight)]


@needs_the_database
async def test_a_schedule_never_fires_for_a_tick_before_it_was_set(
    sessions: async_sessionmaker[AsyncSession], tenant: Tenant
) -> None:
    async with sessions.begin() as session:
        await schedules.put_schedules(session, an_app(tenant), None, [ScheduleAsked(FLOW, DAILY)])
    await tick(sessions)
    assert await runs_of(sessions, tenant) == []
    async with sessions.begin() as session:
        (standing,) = await schedules.list_schedules(session, an_app(tenant))
    assert standing.last_tick is None


@needs_the_database
async def test_a_tick_is_skipped_while_the_run_of_one_before_waits_for_a_process(
    sessions: async_sessionmaker[AsyncSession], tenant: Tenant
) -> None:
    """An app nobody runs keeps one run waiting, and the schedule still moves past the tick it skipped."""
    app = an_app(tenant)
    async with sessions.begin() as session:
        await schedules.put_schedules(session, app, None, [ScheduleAsked(FLOW, DAILY)])
    midnight = crons.latest_at_or_before(crons.parse(DAILY), UTC, now())
    yesterday, waiting = midnight - timedelta(days=1), f"run_{secrets.token_hex(4)}"
    async with sessions.begin() as session:
        await RunRepository(session).create_once(
            app, waiting, FLOW, key_of(yesterday), {"at": "…", "cron": DAILY}, yesterday
        )
        await session.execute(
            update(FlowSchedule)
            .where(FlowSchedule.org == tenant.org)
            .values(set_at=yesterday - timedelta(hours=1), last_tick=yesterday)
        )
    await tick(sessions)
    assert [run.id for run in await runs_of(sessions, tenant)] == [waiting]
    async with sessions.begin() as session:
        (standing,) = await schedules.list_schedules(session, app)
    assert standing.last_tick == midnight, "the tick skipped is dealt with"
    async with sessions.begin() as session:
        await session.execute(
            update(FlowRun).where(FlowRun.id == waiting).values(leased_until=now() + timedelta(minutes=1))
        )
        await session.execute(update(FlowSchedule).where(FlowSchedule.org == tenant.org).values(last_tick=yesterday))
    await tick(sessions)
    assert [run.key for run in await runs_of(sessions, tenant)] == [key_of(yesterday), key_of(midnight)], (
        "a run a process holds is not waiting: the next tick starts its own"
    )
