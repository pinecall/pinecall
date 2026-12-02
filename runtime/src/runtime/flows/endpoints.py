"""The flows endpoints: an event sent to an app, the work its process is owed, its runs, journals and schedules."""

from typing import Annotated

from fastapi import APIRouter, Query

from runtime.enums import RunStatus
from runtime.flows import schemas
from runtime.flows.auth import ReadsMail, TheApp, TheAppRead, TheLiveSide
from runtime.flows.service import mail, runs, schedules, steps
from runtime.handles import TheSessions
from runtime.live.auth import AppKey
from runtime.postgres import Session

router = APIRouter()


@router.post("/v1/apps/{app}/events", status_code=202)
async def send_event(app: TheApp, body: schemas.EventRequest, session: Session) -> schemas.EventSent:
    """Send an event to the app: kept until its process hears it, and it wakes a run waiting for one like it."""
    return schemas.EventSent.of(await runs.send_event(session, app, body.name, body.data))


@router.post("/v1/apps/{app}/events/{event_id}/heard", status_code=204)
async def hear_event(app: TheApp, event_id: int, session: Session) -> None:
    """The app's process handled the event."""
    await runs.hear_event(session, app, event_id)


# No session of the request's: each look of the wait is a transaction of its own.
@router.post("/v1/apps/{app}/work")
async def take_work(app: TheApp, body: schemas.WorkRequest, sessions: TheSessions) -> schemas.Work:
    """What the app's process is owed, waited for up to `wait_s`: unheard events, and the runs ready to go on."""
    return schemas.Work.of(await runs.wait_for_work(sessions, app, body.wait_s))


@router.post("/v1/apps/{app}/runs", status_code=201)
async def start_run(app: TheApp, body: schemas.StartRequest, session: Session) -> schemas.RunRow:
    """Start a flow with an input; the same key is the same run."""
    return schemas.RunRow.of(await runs.start_run(session, app, body.flow, body.key, body.input))


@router.get("/v1/apps/{app}/runs")
async def list_runs(
    app: TheAppRead,
    session: Session,
    flow: Annotated[str | None, Query()] = None,
    status: Annotated[str | None, Query()] = None,
) -> schemas.RunList:
    """The app's runs, newest first; of one flow, or in one status, when named."""
    found = await runs.list_runs(session, app, flow, status)
    return schemas.RunList(runs=[schemas.RunRow.of(run) for run in found])


@router.get("/v1/apps/{app}/runs/{run}")
async def read_run(app: TheAppRead, run: str, session: Session) -> schemas.RunRow:
    """One run with its journal."""
    return schemas.RunRow.of(await runs.get_run(session, app, run))


@router.post("/v1/apps/{app}/runs/{run}/steps", status_code=201)
async def write_step(
    app: TheApp,
    run: str,
    body: schemas.StepRequest,
    actor: AppKey,
    side: TheLiveSide,
    session: Session,
) -> schemas.RunRow:
    """Write the run's next step: a sleep, a wait, a call, a text, or what a step the process ran came to."""
    return schemas.RunRow.of(await steps.write_step(session, side, app, run, actor.asked_by, body))


@router.post("/v1/apps/{app}/runs/{run}/end")
async def end_run(app: TheApp, run: str, body: schemas.EndRequest, session: Session) -> schemas.RunRow:
    """The flow returned, or threw: the run is over."""
    return schemas.RunRow.of(await runs.end_run(session, app, run, RunStatus(body.status), body.error, body.result))


@router.post("/v1/apps/{app}/runs/{run}/cancel")
async def cancel_run(app: TheApp, run: str, session: Session) -> schemas.RunRow:
    """Stop a run where it stands."""
    return schemas.RunRow.of(await runs.cancel_run(session, app, run))


# The app's process says its whole set as its flow loop starts: a release with none drops the ones before.
@router.put("/v1/apps/{app}/schedules")
async def put_schedules(app: TheApp, body: schemas.SchedulesRequest, session: Session) -> schemas.ScheduleList:
    """Make the app's schedules these: each flow on its cron, read in the zone given."""
    asked = [schedules.ScheduleAsked(one.flow, one.cron) for one in body.schedules]
    found = await schedules.put_schedules(session, app, body.timezone, asked)
    return schemas.ScheduleList(schedules=[schemas.ScheduleRow.model_validate(one) for one in found])


@router.get("/v1/apps/{app}/schedules")
async def list_schedules(app: TheAppRead, session: Session) -> schemas.ScheduleList:
    """The app's schedules, with the last tick each dealt with and the next to come."""
    found = await schedules.list_schedules(session, app)
    return schemas.ScheduleList(schedules=[schemas.ScheduleRow.model_validate(one) for one in found])


# Beside the number's other doors (telephony), here where both are read: an address an app reads keeps its
# emails as the app's events, and one its agent answers keeps them in its conversations.
@router.get("/v1/numbers/{number}/mail")
async def list_received_mail(
    number: str, actor: ReadsMail, session: Session, limit: Annotated[int, Query(ge=1, le=200)] = 100
) -> schemas.ReceivedMailList:
    """The emails the address received, newest first: who sent each, when, its subject and its words."""
    received = await mail.list_received(session, actor.scope, number, limit)
    return schemas.ReceivedMailList(address=number, mail=[schemas.ReceivedMail.model_validate(one) for one in received])
