"""A flow's runs as its process moves them: started once, cancelled by an event, taken further."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal

from pinecall import _app_work
from pinecall._app_work import AppDoor, KeptRun
from pinecall.flows import WAITING, Flow, SlugOf, Step, StepUnwritten, parked
from pinecall.wire._names import JsonObject


async def started(door: AppDoor, of: Flow, key: str, given: Mapping[str, object]) -> KeptRun:
    """Start a run of the flow; the same key is the same run."""
    return await _app_work.start_run(door, of.name, key, given)


async def cancelled(door: AppDoor, of: Flow, event: str, data: JsonObject) -> int:
    """Cancel the flow's waiting runs an event names; how many."""
    asking = [when for named, when in of.cancels if named == event]
    if not asking:
        return 0
    stopped = 0
    for status in WAITING:
        for run in await _app_work.runs_of(door, of.name, status):
            if any(when(data, run.input) for when in asking):
                await _app_work.cancel_run(door, run.id)
                stopped += 1
    return stopped


@dataclass(frozen=True)
class Advanced:
    """Where a stretch of a run left it; a failed one says what its function raised."""

    status: Literal["parked", "done", "failed"]
    error: str | None = None


async def advance(door: AppDoor, of: Flow, run: KeptRun, slug_of: SlugOf) -> Advanced:
    """Run the flow's function against its journal, one stretch; end the run as it returns."""
    try:
        returned = await of.body(run.input, Step(door, of, run, slug_of))
    except parked:
        return Advanced("parked")
    except StepUnwritten:
        raise
    except Exception as thrown:  # noqa: BLE001 - a flow that raises ends its run, never the process
        error = f"{type(thrown).__name__}: {thrown}"
        await _app_work.end_run(door, run.id, "failed", error)
        return Advanced("failed", error)
    await _app_work.end_run(door, run.id, "done", result=returned)
    return Advanced("done")
