"""A flow's runs and what they are owed: an event kept until heard, a run started once, what wakes it."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from runtime.actor import Scope
from runtime.enums import RunStatus
from runtime.exceptions import NotFound
from runtime.flows.models import AppEvent, FlowRun, FlowStep
from runtime.flows.repository import App, CalledRun, EventRepository, RunRepository, StepRepository
from runtime.flows.service.moves import finish, wake
from runtime.kit.crypto import random_id
from runtime.kit.retry import until
from runtime.kit.text import Json, JsonObject
from runtime.kit.time import now
from runtime.scoping import box_wide
from runtime.telephony import service as telephony

# A process that took work and died gives it back after this long; one that lives asks again sooner.
LEASED_FOR = timedelta(seconds=60)
# How often a process waiting for work is looked for again, within the wait it asked for.
LOOKED_EVERY_S = 1.0
# What one answer of the work endpoint hands out, and what the loops move in one pass.
MOST_AT_ONCE = 50
# The runs a list answers.
MOST_LISTED = 200
# The call ends a dial placed that reached nobody.
UNANSWERED = frozenset({"no_answer", "busy", "dial_failed"})
# What a call step comes to when its call showed no end within LONGEST_CALL.
NEVER_ENDED = "never_ended"


@dataclass(frozen=True, slots=True)
class RunWithSteps:
    """A run and its journal, as its app's process is handed it."""

    run: FlowRun
    steps: Sequence[FlowStep]


@dataclass(frozen=True, slots=True)
class Work:
    """What an app's process is owed: the events it has not heard, and the runs ready to go on."""

    events: Sequence[AppEvent]
    runs: Sequence[RunWithSteps]


# ── events ──


# An event that lands between a flow deciding to wait and its wait step being written wakes nobody (the
# run is still ready), and a wait never looks at the events already kept: it is for the next one. A flow
# that must not miss one waits first and has the event sent after.
async def send_event(session: AsyncSession, app: App, name: str, data: JsonObject) -> AppEvent:
    """Keep an event for the app, and wake the runs that were waiting for one like it."""
    scope = app.scope
    event = await EventRepository(session).add(
        AppEvent(org=scope.org, env=scope.env, app=app.name, name=name, data=data)
    )
    steps = StepRepository(session)
    for run in await RunRepository(session).list_waiting_on(app, name):
        if _matches(run.waits_match or {}, data):
            await wake(steps, run, data)
    return event


# An email to an address an app reads (`routes.app`), handed in by the live side's inbox reader: an event of
# the app's as any other, kept until its process hears it, which starts the runs `app.on` names for it.
async def receive_mail(
    sessions: async_sessionmaker[AsyncSession], reader: telephony.MailReader, name: str, data: JsonObject
) -> None:
    """Keep an email for the app whose flows read its address, as its event."""
    async with sessions.begin() as session:
        await send_event(session, App(Scope(reader.org, reader.env), reader.app), name, data)


async def hear_event(session: AsyncSession, app: App, event_id: int) -> None:
    """The app's process handled the event: it is owed no more."""
    if not await EventRepository(session).mark_heard(app, event_id, now()):
        raise NotFound(f"no event {event_id} owed to the app {app.name}")


# ── work ──


# The bounded wait of one request, never a loop of the box's: a transaction of its own each look, so
# what one look took is another process's to see at once.
async def wait_for_work(sessions: async_sessionmaker[AsyncSession], app: App, wait_s: float) -> Work:
    """What the app's process is owed, waited for up to `wait_s` seconds."""

    async def look() -> Work | None:
        async with sessions() as session, session.begin():
            owed = await _lease_work(session, app)
        return owed if owed.events or owed.runs else None

    return await until(look, every_s=LOOKED_EVERY_S, within_s=wait_s) or Work(events=(), runs=())


async def _lease_work(session: AsyncSession, app: App) -> Work:
    at = now()
    events = await EventRepository(session).lease_owed(app, at, at + LEASED_FOR, MOST_AT_ONCE)
    ready = await RunRepository(session).lease_ready(app, at, at + LEASED_FOR, MOST_AT_ONCE)
    journals: dict[str, list[FlowStep]] = {run.id: [] for run in ready}
    for step in await StepRepository(session).list_of_runs(list(journals)):
        journals[step.run].append(step)
    return Work(events=events, runs=[RunWithSteps(run, journals[run.id]) for run in ready])


# ── runs ──


async def start_run(session: AsyncSession, app: App, flow: str, key: str, given: JsonObject) -> FlowRun:
    """Start the flow with this input; the same key is the same run."""
    return await RunRepository(session).create_once(app, random_id("run_", 8), flow, key, given, now())


async def get_run(session: AsyncSession, app: App, run: str) -> RunWithSteps:
    """The run and its journal."""
    found = await find_run(session, app, run)
    return RunWithSteps(found, await StepRepository(session).list_of_run(found.id))


# The filter takes any word, as it always did: one no run is ever in lists nothing.
async def list_runs(session: AsyncSession, app: App, flow: str | None, status: str | None) -> Sequence[FlowRun]:
    """The app's runs, newest first; of one flow, or in one status, when named."""
    if status is not None and status not in frozenset(RunStatus):
        return []
    named = None if status is None else RunStatus(status)
    return await RunRepository(session).list_newest(app, flow, named, MOST_LISTED)


async def end_run(
    session: AsyncSession, app: App, run: str, outcome: RunStatus, error: str | None, result: Json = None
) -> FlowRun:
    """The flow returned or threw: the run is over, with what it returned kept beside it."""
    found = await find_run(session, app, run, locked=True)
    finish(found, outcome, error, result)
    return found


# A call the run placed goes on: it is a conversation somebody is having, and it ends as any other does.
async def cancel_run(session: AsyncSession, app: App, run: str) -> FlowRun:
    """Stop a run where it stands; one that is over stays as it ended."""
    found = await find_run(session, app, run, locked=True)
    finish(found, RunStatus.cancelled, None)
    return found


# ── what wakes a run ──


# Both read every org's runs, as the box: each is flushed before the block ends, so what it wrote is
# written as the box too, whoever calls it.
async def wake_due(session: AsyncSession) -> int:
    """Wake the runs whose sleep is over and the waits that gave up; how many."""
    steps = StepRepository(session)
    with box_wide():
        due = await RunRepository(session).list_due(now(), MOST_AT_ONCE)
        for run in due:
            await wake(steps, run, None)
        await session.flush()
    return len(due)


async def wake_called(session: AsyncSession) -> int:
    """Wake the runs whose call ended, with how it ended, and those that waited for one long enough; how many."""
    steps = StepRepository(session)
    with box_wide():
        called = await RunRepository(session).list_called_and_over(now(), MOST_AT_ONCE)
        for one in called:
            await wake(steps, one.run, _end_of(one))
        await session.flush()
    return len(called)


def _end_of(called: CalledRun) -> JsonObject:
    if not called.ended:
        return {"answered": False, "reason": NEVER_ENDED, "call": called.run.call}
    reason = called.end_reason or ""
    return {"answered": reason not in UNANSWERED, "reason": reason, "call": called.run.call}


# ── reading ──


async def find_run(session: AsyncSession, app: App, run: str, *, locked: bool = False) -> FlowRun:
    """The app's run by its id, held for this transaction when `locked`; NotFound when the app has none."""
    found = await RunRepository(session).find(app, run, locked=locked)
    if found is None:
        raise NotFound(f"no run {run} of the app {app.name}")
    return found


# Every key the wait named is in the event, with the same value.
def _matches(wanted: Mapping[str, Any], data: Mapping[str, Any]) -> bool:
    return all(data.get(key) == value for key, value in wanted.items())
