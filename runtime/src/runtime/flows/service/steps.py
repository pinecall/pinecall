"""A run's journal, written in order: each step as its kind asks it of the gateway, and what it came to."""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Protocol

from sqlalchemy.ext.asyncio import AsyncSession

from runtime.actor import Scope
from runtime.calls import service as calls
from runtime.enums import Channel, RunStatus
from runtime.exceptions import (
    Conflict,
    PinecallError,
    ServiceUnavailable,
    TooManyRequests,
    UpstreamError,
    ValidationError,
)
from runtime.flows.models import FlowRun, FlowStep
from runtime.flows.repository import App, MarkRepository, RunRepository, StepRepository
from runtime.flows.service.moves import Call, Clock, Event, park
from runtime.flows.service.runs import LEASED_FOR, find_run, send_event
from runtime.kit.text import JsonObject
from runtime.kit.time import now
from runtime.live import service as live
from runtime.wire.flows import (
    CallStep,
    EmitStep,
    ExtractStep,
    NoteStep,
    RunStep,
    SeenStep,
    SleepStep,
    StepSent,
    TemplateStep,
    TextStep,
    WaitStep,
)
from runtime.wire.parts import Supervisor

# The runs of one org that may wait for a clock, an event or a call at once.
MOST_PARKED = 10000
# The longest a run sleeps or waits.
LONGEST_WAIT = timedelta(days=90)
# The longest a run waits for the call it placed to end. A call is held to its ceiling and the reaper ends
# one nothing runs any more, so a call that shows no end after this lost it: the run goes on, told so.
# Until 2026-11 a run waited for its call with no hour at all, and one whose call never ended waited for good.
LONGEST_CALL = timedelta(days=1)

TOO_MANY_PARKED = f"this org has {MOST_PARKED} runs waiting already: let some end, or cancel them"
TOO_FAR = f"a run sleeps or waits {LONGEST_WAIT.days} days at most"

# The refusal that is flows' own: no app holds the agent, so nothing was asked of the dial.
NO_APP = "no_app"


# ── what a call step asks of the live side ──


# Both are handed in by name (`flows/auth.py`). The dial takes `LiveParts`, which never leaves the live
# side: the gateway hands flows the dial already bound to it.
class Holders(Protocol):
    """Who takes an agent's calls now."""

    def find_serving(self, scope: Scope, slug: str) -> object | None:
        """The socket a call opened in this scope goes to, or None when no app holds the agent."""
        ...


type Dial = Callable[[AsyncSession, live.Placement], Awaitable[live.PlacedCall]]
type SendText = Callable[[AsyncSession, live.Texting], Awaitable[live.Texted]]
type SendTemplate = Callable[[AsyncSession, Scope, str, live.Templating, Supervisor], Awaitable[live.Templated]]
type Extract = Callable[[AsyncSession, Scope, live.Extracting], Awaitable[JsonObject]]
type Note = Callable[[AsyncSession, Scope, live.Noting], Awaitable[datetime]]


@dataclass(frozen=True, slots=True)
class LiveSide:
    """What a step reaches of the live side: who holds an agent, the dial, the text, the template, the model, a note."""

    holders: Holders
    dial: Dial
    text: SendText
    template: SendTemplate
    extract: Extract
    note: Note


# ── a step ──


# A step that is over as it is written leaves the run in its process's hands, held a while longer: until
# 2026-11 no step renewed the lease, and of two processes of one app the second was handed a run the
# first was still writing once a stretch of it passed LEASED_FOR, so the flow's code ran twice.
async def write_step(
    session: AsyncSession, side: LiveSide, app: App, run: str, asked_by: str, sent: StepSent
) -> FlowRun:
    """Write the run's next step. One sent again is the one already written, so a retry writes nothing twice."""
    found = await find_run(session, app, run, locked=True)
    steps = StepRepository(session)
    written = await steps.find_at(found.id, sent.seq)
    if written is not None:
        if written.kind != sent.kind:
            raise Conflict(
                f"step {sent.seq} of run {run} was written as a {written.kind}, and a {sent.kind} was sent: "
                "the flow's code changed under a run"
            )
        return found
    if found.status != RunStatus.ready:
        raise Conflict(f"run {run} is {found.status}: a step is written by the process that holds a ready run")
    have = await steps.count_of_run(found.id)
    if sent.seq != have + 1:
        raise Conflict(f"run {run} has {have} steps and step {sent.seq} was sent: the journal is written in order")
    row = FlowStep(run=found.id, seq=sent.seq, org=found.org, kind=sent.kind, asked=dict(sent.asked))
    match sent.read():
        case RunStep(result=result):
            row.result = {"value": result}
        case EmitStep(name=name, data=data):
            await send_event(session, app, name, data)
            row.result = {"value": None}
        case SleepStep(until=hour):
            await _park(session, found, Clock(hour))
        case WaitStep(event=event, match=wanted, until=hour):
            await _park(session, found, Event(event, wanted, hour))
        case CallStep() as asked:
            refused = await _call(session, side.holders, side.dial, app, found, sent.seq, asked, asked_by)
            if refused is not None:
                row.result = {"value": refused}
        case TextStep() as asked:
            row.result = {"value": await _text(session, side, app, asked, asked_by)}
        case TemplateStep() as asked:
            row.result = {"value": await _template(session, side, app, asked, asked_by)}
        case ExtractStep() as asked:
            row.result = {"value": await _extract(session, side, app, found, asked)}
        case SeenStep() as asked:
            row.result = {"value": await _see(session, app, found, asked)}
        case NoteStep(to=to, key=key, data=data, for_s=for_s):
            until = await side.note(session, app.scope, live.Noting(to, key, data, for_s))
            row.result = {"value": {"noted": True, "until": until.isoformat()}}
    if found.status == RunStatus.ready:
        found.leased_until, found.moved_at = now() + LEASED_FOR, now()
    await steps.add(row)
    return found


# A dial the guards refuse is the step's answer, never an error: the flow reads which guard and goes on.
# Every refusal of flows' own comes before the dial: until 2026-11 the call was placed and then the
# ceiling of parked runs could refuse the step, so the request rolled back with a phone ringing, the
# journal held no step, and the flow's next stretch placed the call again. What is left of that is the
# moment between the dial and this transaction's commit: the call's id is the run's and the step's, and
# a dial asked again for them finds the call it placed and places none.
async def _call(
    session: AsyncSession,
    holders: Holders,
    dial: Dial,
    app: App,
    run: FlowRun,
    seq: int,
    asked: CallStep,
    asked_by: str,
) -> JsonObject | None:
    if holders.find_serving(app.scope, asked.agent) is None:
        return {"answered": False, "refused": NO_APP, "message": f"nobody holds {asked.agent}"}
    at = now()
    await _check_can_park(session, run, at + LONGEST_CALL)
    placement = live.Placement(
        scope=app.scope,
        agent=asked.agent,
        to=asked.to,
        shown=asked.from_,
        asked_by=asked_by,
        at=at,
        state=asked.state,
        metadata=asked.metadata | {"flow_run": run.id, "flow_step": seq},
        greeting=asked.greeting,
        instruction=asked.instruction,
        call=calls.call_id_of(f"{run.id}/{seq}"),
    )
    # `refused` is the name of the class that was raised, as it always was, and a flow branches on it: an
    # exception renamed changes what every flow reads. Which words it should be instead is not decided.
    try:
        placed = await dial(session, placement)
    except PinecallError as refused:
        return {"answered": False, "refused": type(refused).__name__, "message": refused.message}
    park(run, Call(placed.call, at + LONGEST_CALL))
    return None


# A text (an SMS, a WhatsApp message, or an email's first) is over as it is written, and what refused it
# is the step's answer as a refused dial is: a WhatsApp contact who last wrote more than Meta's 24 hours
# ago is a Conflict the flow reads. A WhatsApp message in the sandbox is answered `simulated`, as a
# template is, and an SMS or an email answers no such key, as it always did. The words are said on the
# conversation before this transaction commits: a step whose request died in that moment is sent again by
# the flow's next stretch, and the contact reads the words twice.
async def _text(session: AsyncSession, side: LiveSide, app: App, asked: TextStep, asked_by: str) -> JsonObject:
    if side.holders.find_serving(app.scope, asked.agent) is None:
        return {"sent": False, "refused": NO_APP, "message": f"nobody holds {asked.agent}"}
    wanted = live.Text(
        to=asked.to,
        text=asked.text,
        shown=asked.from_,
        subject=asked.subject,
        metadata=asked.metadata,
        instruction=asked.instruction,
        channel=None if asked.channel is None else Channel(asked.channel),
    )
    by = Supervisor(id=asked_by, name=None)
    try:
        texted = await side.text(session, live.Texting(app.scope, asked.agent, wanted, by, now()))
    except PinecallError as refused:
        return {"sent": False, "refused": type(refused).__name__, "message": refused.message}
    said: JsonObject = {"sent": True, "call": texted.call, "from": texted.shown}
    return {**said, "simulated": True} if texted.simulated else said


# A WhatsApp template is over as Meta takes it, and in the sandbox as it is answered: nothing is sent
# there, and the step's answer says so (`simulated`). With its words given it opens the contact's
# conversation, which somebody must hold the agent for; with none it opens nothing.
async def _template(session: AsyncSession, side: LiveSide, app: App, asked: TemplateStep, asked_by: str) -> JsonObject:
    wanted = live.Templating(
        asked.to, asked.template, asked.language, tuple(asked.variables), asked.from_, asked.text, asked.metadata
    )
    try:
        sent = await side.template(session, app.scope, asked.agent, wanted, Supervisor(id=asked_by, name=None))
    except PinecallError as refused:
        answer = {"sent": False, "refused": type(refused).__name__, "message": refused.message}
        return {**answer, "transient": _passes(refused)}
    said = {"sent": True, "simulated": sent.simulated, "message_id": sent.message_id, "from": sent.shown}
    return {**said, "call": sent.call}


# A model reads the words into the schema's object, outside any call: no conversation is opened and
# nothing is listed among the calls. What refused it (a key nobody lends, the org's messages used up, a
# model that would not answer by the schema) is the step's answer as a refused text is, and the request
# the model was asked is metered whether it answered or not, as an entry of no log (`calls.meter`).
async def _extract(session: AsyncSession, side: LiveSide, app: App, run: FlowRun, asked: ExtractStep) -> JsonObject:
    try:
        return {"data": await side.extract(session, app.scope, live.Extracting.of(app.name, run.flow, run.id, asked))}
    except PinecallError as refused:
        return {"data": None, "refused": type(refused).__name__, "message": refused.message}


# What refused a send and may not refuse it in a while: nobody held the agent yet, a limit of the moment,
# the box short of something, or Meta not answering. Meta's own refusal of the message (a number that is
# not on WhatsApp, a template it does not have) is none of them: asked again, it is refused again.
def _passes(refused: PinecallError) -> bool:
    if isinstance(refused, UpstreamError):
        return refused.retryable
    return isinstance(refused, Conflict | TooManyRequests | ServiceUnavailable)


# The key is marked as it is asked of, in one statement: of two runs that ask at once, one is told nobody
# passed. A mark held by a run that failed or was cancelled does not count, so what a run marked and then
# could not do (a template Meta never took) is asked of again by the next run as if nobody had passed.
async def _see(session: AsyncSession, app: App, run: FlowRun, asked: SeenStep) -> JsonObject:
    at = now()
    since = None if asked.within_s is None else at - timedelta(seconds=asked.within_s)
    held = await MarkRepository(session).take(app, asked.key, run.id, since, at)
    return {"seen": held is not None, "at": None if held is None else held.isoformat()}


async def _park(session: AsyncSession, run: FlowRun, on: Clock | Event) -> None:
    await _check_can_park(session, run, on.until)
    park(run, on)


async def _check_can_park(session: AsyncSession, run: FlowRun, hour: datetime | None) -> None:
    if await RunRepository(session).count_parked(run.org) >= MOST_PARKED:
        raise Conflict(TOO_MANY_PARKED)
    if hour is not None and hour - now() > LONGEST_WAIT:
        raise ValidationError(TOO_FAR)
