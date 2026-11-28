"""A run's moves: ready in its process's hands, parked while it waits, over once; the only code that sets them."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime

from runtime.enums import OVER, PARKED, RunStatus
from runtime.exceptions import Conflict
from runtime.flows.models import FlowRun
from runtime.flows.repository import StepRepository
from runtime.kit.text import Json, JsonObject
from runtime.kit.time import now

# A run is ready in its process's hands, parked while it waits (for the clock, an event or a call) and
# over once. Only the process that holds it ready parks it or ends it; whatever it waited for wakes it;
# it is cancelled from wherever it stands; nothing moves a run that is over. Until 2026-11 four
# functions each set the status and their own subset of the columns beside it, and no table said which
# moves there are: a process could end a run that slept, and its row read `done` with its hour still set.
MOVES: Mapping[RunStatus, frozenset[RunStatus]] = {
    RunStatus.ready: PARKED | OVER,
    **{parked: frozenset({RunStatus.ready, RunStatus.cancelled}) for parked in PARKED},
}


@dataclass(frozen=True, slots=True)
class Clock:
    """A run sleeps until a time."""

    until: datetime


@dataclass(frozen=True, slots=True)
class Event:
    """A run waits for an event of a name whose data has what `match` names, until it gives up."""

    name: str
    match: JsonObject
    until: datetime | None


@dataclass(frozen=True, slots=True)
class Call:
    """A run waits for the call it placed to end, and no longer than until a time."""

    id: str
    until: datetime


type Waiting = Clock | Event | Call


# `park`, `wake` and `finish` are the only code that sets a run's status, and each writes every column
# of what it waits for and of its lease. The status is a cache of the journal's open step: a run is
# parked exactly while its last step has no result.
def park(run: FlowRun, on: Waiting) -> None:
    """The run waits: for the clock, for an event, or for the call it placed."""
    match on:
        case Clock(until=hour):
            _move(run, RunStatus.sleeping, wake_at=hour)
        case Event(name=name, match=wanted, until=hour):
            _move(run, RunStatus.waiting, wake_at=hour, waits_for=name, waits_match=wanted)
        case Call(id=call, until=hour):
            _move(run, RunStatus.calling, wake_at=hour, call=call)


async def wake(steps: StepRepository, run: FlowRun, value: Json) -> None:
    """What the run waited for came: its open step is over with that, and the run is ready to go on."""
    opened = await steps.find_open(run.id)
    if opened is not None:
        opened.result = {"value": value}
    _move(run, RunStatus.ready)


def finish(run: FlowRun, outcome: RunStatus, error: str | None, result: Json = None) -> None:
    """The run is over, as it ended and with what its function returned; one that was over stays as it ended."""
    if run.status in OVER:
        return
    _move(run, outcome)
    run.error = error
    run.result = result


def _move(
    run: FlowRun,
    to: RunStatus,
    *,
    wake_at: datetime | None = None,
    waits_for: str | None = None,
    waits_match: JsonObject | None = None,
    call: str | None = None,
) -> None:
    if to not in MOVES.get(run.status, frozenset()):
        raise Conflict(
            f"run {run.id} is {run.status} and cannot be {to}: a run is ended by the process that holds it ready"
        )
    run.status, run.leased_until, run.moved_at = to, None, now()
    run.wake_at, run.waits_for, run.waits_match, run.call = wake_at, waits_for, waits_match, call
