"""`CallWorld`: the live call an agent serves — its line, its room, its turns, and its verbs."""

import asyncio
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass, field
from typing import TypeVar, cast, overload

from pinecall import _answers
from pinecall._answers import Answer, Attended, Transferred, Waiting
from pinecall._asking import Asked
from pinecall._calls import interruptible, noted
from pinecall._room import History, Participant, Room, Seat, Turn
from pinecall._rules import WRITTEN
from pinecall._schemas import ModelT, asked_of, read_answer
from pinecall.client import Found
from pinecall.errors import PinecallError
from pinecall.tasks import Task
from pinecall.wire._names import Channel, Direction, JsonObject, Medium
from pinecall.wire.commands import (
    AgentReply,
    AgentSay,
    CallAttention,
    CallCallback,
    CallClaim,
    CallDtmf,
    CallHangup,
    CallHold,
    CallOptOut,
    CallTransfer,
    CallUnhold,
    RoomSend,
)
from pinecall.wire.events_call import (
    AttentionAnswered,
    CallClaimed,
    CallEnded,
    CallTransferred,
    ContactNoted,
)
from pinecall.wire.events_turn import AgentTurnEnded, UserTurnEnded
from pinecall.wire.frames import WireModel
from pinecall.wire.parts import Contact, TransferMode
from pinecall.wire.room import ParticipantJoined, ParticipantLeft, ParticipantSpeaking

# How long `say` and `reply` wait for the turn they asked for.
SPOKEN_WITHIN_S = 30.0
# The far end may ring for 25 s before the transfer fails.
TRANSFERRED_WITHIN_S = 90.0
# How much longer than its own wait an ask for a person waits for the entry that answers it.
A_MOMENT_S = 15.0

NO_GATEWAY_TO_SEARCH = "this call cannot search: no gateway is serving it"
NO_GATEWAY_TO_READ = "this conversation cannot be read: no gateway is serving it"

# A search the gateway runs for this call.
Searching = Callable[[str, int | None], Awaitable[list[Found]]]

# A model's reading the gateway runs for this call: what it is asked, and what it answered.
Extracting = Callable[[JsonObject], Awaitable[JsonObject]]

# How the call sends a command: its type and its data.
Send = Callable[[str, WireModel], None]

_T = TypeVar("_T")

Passing = Callable[["type | str", Mapping[str, object]], Awaitable[str]]
"""What passes a call to a teammate, answering what the model is told."""


@dataclass(frozen=True)
class Line:
    """The call as the prompt reads it: its channel, its medium, the page's code, its notes.

    With no call at all (`pinecall prompt`), a phone call's. `notes` is what an app left for
    whoever is on the line (`step.note`): a view reads `call.notes.get("aviso")`.
    """

    channel: Channel = "phone"
    medium: Medium | None = None
    claimed: str | None = None
    notes: JsonObject = field(default_factory=JsonObject)


@dataclass(frozen=True)
class CallLine:
    """What a call is when it opens: its id, who is on it, by which channel, on which day."""

    id: str
    contact: str = ""
    from_: str | None = None
    to: str | None = None
    channel: Channel = "phone"
    direction: Direction | None = None
    caller: Contact | None = None
    metadata: JsonObject = field(default_factory=JsonObject)
    notes: JsonObject = field(default_factory=JsonObject)
    medium: Medium | None = None
    today: str | None = None
    claimed: str | None = None


class CallWorld:
    """The live call an agent instance serves, folded from its entries; each verb one command.

    A verb that waits for the log to say how it went answers with an `Answer`.
    """

    def __init__(
        self,
        line: CallLine,
        send: Send | None = None,
        searching: Searching | None = None,
        loop: asyncio.AbstractEventLoop | None = None,
    ) -> None:
        """A call on `line`; with no `send`, an offline one whose verbs go nowhere."""
        self.id = line.id
        self.contact = line.contact
        self.from_ = line.from_
        self.to = line.to
        """The number called, or the agent a visitor reached."""
        self.channel: Channel = line.channel
        self.direction = line.direction
        """`inbound` when the public reached the agent, `outbound` when the agent dialed."""
        self.caller = line.caller
        """Who is on the line as far as the platform knows: `name`, `phone`, `email`; or None."""
        self.metadata = line.metadata
        """What the call was opened with and sealed, as a token's `metadata`; empty when none."""
        self.notes: JsonObject = dict(line.notes)
        """What an app left for whoever is on the line (`step.note`), key by key.

        `self.call.notes["aviso"]`: read as the call opened, and a note left while it runs is here
        at once; empty when nothing stands.
        """
        self.medium: Medium = line.medium or ("text" if line.channel in WRITTEN else "voice")
        self.today = line.today
        """The day the call opened, `YYYY-MM-DD`."""
        self.claimed = line.claimed
        """The page's code this call claimed, or None."""
        self._send: Send = send or nowhere
        self._searching = searching
        self._loop = loop
        self.room = Room(self._send)
        self.history = History()
        self.cause: tuple[str, int] | None = None
        """The outside event a hook is running for, so a write in it can name what caused it."""
        self._speaking: Waiting[bool] = Waiting(loop)
        self._transfers: Waiting[Transferred] = Waiting(loop)
        self._asks: Waiting[Attended] = Waiting(loop)
        self.scene: str | None = None
        """The scene of the caller's screen now (`scenes`), or None for none."""
        self.shown: object = None
        """What `show` put over the screen, or None."""
        self.handed: Mapping[str, object] | None = None
        """What the teammate that passed this call handed it, or None."""
        self.shared: dict[str, object] = {}
        """What the agents of one call share: what the first one wrote, the next one reads."""
        self._ask: Callable[[Task[object]], Answer[object]] | None = None
        self._asked: Callable[[], Asked | None] = lambda: None
        self._showing: Callable[[], None] = lambda: None
        self._passing: Passing | None = None

    def line(self) -> Line:
        """The call as the prompt reads it."""
        return Line(self.channel, self.medium, self.claimed, self.notes)

    # ── the verbs ──

    def say(self, text: str, *, allow_interruptions: bool | None = None) -> Answer[bool]:
        """Say this, verbatim, now; answers True once the turn lands, False if it never does."""
        self._send(
            "agent.say",
            AgentSay.model_validate({"text": text} | interruptible(allow=allow_interruptions)),
        )
        return self._speaking.answer(SPOKEN_WITHIN_S, False)  # noqa: FBT003 - what a turn that never landed answers

    def reply(self, instructions: str, *, allow_interruptions: bool | None = None) -> Answer[bool]:
        """Make the model speak now, following words the caller never hears; answers as `say`."""
        asked = {"instructions": instructions} | interruptible(allow=allow_interruptions)
        self._send("agent.reply", AgentReply.model_validate(asked))
        return self._speaking.answer(SPOKEN_WITHIN_S, False)  # noqa: FBT003 - what a turn that never landed answers

    def send(self, topic: str, data: JsonObject, *, to: str | None = None) -> None:
        """Send a payload to the browsers in the room; the log keeps its size, not its content."""
        self._send(
            "room.send", RoomSend.model_validate({"topic": topic, "data": data} | given(to=to))
        )

    def search(self, query: str, *, k: int | None = None) -> Answer[list[Found]]:
        """Search the bases attached to the agent; the gateway runs it for this call and logs it."""
        searching = self._searching
        if searching is None:
            raise PinecallError(NO_GATEWAY_TO_SEARCH)
        return Answer(_answers.scheduled(self._loop, lambda: searching(query, k)))

    def participant(self, identity: str) -> Seat:
        """One participant's verbs: `call.participant(identity).mute()`."""
        return Seat(identity, self._send)

    def invite(self, to: str, kind: str = "sip") -> None:
        """Bring a number in as a phone leg (`sip`), or an identity as a participant."""
        self.room.invite(to, kind)

    def transfer(self, to: str, *, mode: TransferMode | None = None) -> Answer[Transferred]:
        """Send the caller to a number: answers how it went; `ok=False`, they are still here."""
        self._send("call.transfer", CallTransfer.model_validate({"to": to} | given(mode=mode)))
        lapsed = Transferred(to, None, ok=False, error=_answers.NO_ANSWER)
        return self._transfers.answer(TRANSFERRED_WITHIN_S, lapsed)

    def attention(self, reason: str, *, wait_s: float) -> Answer[Attended]:
        """Ask for a person; the caller waits until one takes the line or `wait_s` passes."""
        self._send("call.attention", CallAttention(reason=reason, wait_s=wait_s))
        return self._asks.answer(
            wait_s + A_MOMENT_S, Attended(ok=False, by=None, error=_answers.NO_ANSWER)
        )

    def hold(self) -> None:
        """Put the caller on hold: they hear hold music, the agent neither speaks nor listens."""
        self._send("call.hold", CallHold())

    def unhold(self) -> None:
        """Take the caller off hold."""
        self._send("call.unhold", CallUnhold())

    def dtmf(self, digits: str) -> None:
        """Send tones: `0-9`, `*`, `#`, and `,` for a pause."""
        self._send("call.dtmf", CallDtmf(digits=digits))

    def claim(self, code: str) -> None:
        """Bind the call to the page showing this four-digit code."""
        self._send("call.claim", CallClaim(code=code))

    def callback(self, number: str, *, when: str | None = None, note: str | None = None) -> None:
        """Leave a request in the log for your backend to call this number back."""
        self._send(
            "call.callback",
            CallCallback.model_validate({"number": number} | given(when=when, note=note)),
        )

    def opt_out(self, note: str | None = None) -> None:
        """The caller asked never to be called again: their number joins the do-not-call list."""
        self._send("call.opt_out", CallOptOut.model_validate(given(note=note)))

    def hangup(self, reason: str | None = None) -> None:
        """End the call; say goodbye first, nothing after it is heard."""
        self._send("call.hangup", CallHangup.model_validate(given(reason=reason)))

    def handoff(self, to: type | str, data: Mapping[str, object] | None = None) -> Answer[str]:
        """Pass the call to an agent of its team, by its class or its slug: `handoff("billing")`."""
        passing = self._passing
        if passing is None:
            named = to if isinstance(to, str) else to.__name__
            raise PinecallError(f"this call has no team: {named} cannot take it")
        return Answer(_answers.scheduled(self._loop, lambda: passing(to, data or {})))

    def ask(self, asked: Task[_T]) -> Answer[_T]:
        """Ask the caller for a task from inside a tool: `self.ask(GetEmail)` on the agent."""
        if self._ask is None:
            raise PinecallError(f"{asked.name} is asked for inside a tool of a served call")
        return cast("Answer[_T]", self._ask(asked))

    @property
    def asking(self) -> Asked | None:
        """What a tool of this call stopped to ask the caller for, or None."""
        return self._asked()

    def show(self, shown: object) -> None:
        """Put a part on the caller's page over the screen: `self.call.show(Map(at=clinic))`."""
        self.shown = shown
        self._showing()

    def asked_by(
        self, asking: Callable[[Task[object]], Answer[object]], asked: Callable[[], Asked | None]
    ) -> None:
        """The bridge's: what asks for a task, and what says what is asked now."""
        self._ask, self._asked = asking, asked

    def shown_by(self, showing: Callable[[], None]) -> None:
        """The bridge's: what draws the page again when something is shown."""
        self._showing = showing

    def passed_by(self, passing: Passing) -> None:
        """The bridge's: what passes the call to a teammate."""
        self._passing = passing

    # ── what the entries teach it ──

    def take(self, event: WireModel, at: float) -> None:
        """Fold one of the call's entries into the room, the turns, and the verbs still waiting."""
        if self._took_as_a_fact(event, at):
            return
        if isinstance(event, UserTurnEnded):
            self.history.took(Turn("user", event.text, event.speech_id, interrupted=False, at=at))
        elif isinstance(event, AgentTurnEnded):
            self.history.took(Turn("agent", event.text, event.speech_id, event.interrupted, at))
            self._speaking.settle(True)  # noqa: FBT003 - the turn landed
        elif isinstance(event, CallTransferred):
            self._transfers.settle(Transferred(event.to, event.mode, event.ok, event.error))
        elif isinstance(event, AttentionAnswered):
            self._asks.settle(Attended(event.ok, event.by, event.error))
        elif isinstance(event, CallEnded):
            # Every verb still waiting is answered now rather than at its ceiling.
            self._speaking.settle(False)  # noqa: FBT003 - the call ended first
            self._transfers.settle(Transferred("", None, ok=False, error=_answers.THE_CALL_ENDED))
            self._asks.settle(Attended(ok=False, by=None, error=_answers.THE_CALL_ENDED))

    def _took_as_a_fact(self, event: WireModel, at: float) -> bool:
        """Fold an entry that changes what the call is (room, code, notes); whether it was one."""
        if isinstance(event, ParticipantJoined):
            self.room.joined(Participant(event.identity, event.kind, event.name, at))
        elif isinstance(event, ParticipantLeft):
            self.room.left(event.identity)
        elif isinstance(event, ParticipantSpeaking):
            self.room.speaking(event.identity, speaking=event.speaking)
        elif isinstance(event, CallClaimed):
            self.claimed = event.code
        elif isinstance(event, ContactNoted):
            self.notes = noted(self.notes, event)
        else:
            return False
        return True


class Conversation(CallWorld):
    """The call as `on_end` is handed it: all a `CallWorld` is, and a model's reading of it."""

    def __init__(
        self,
        line: CallLine,
        send: Send | None = None,
        searching: Searching | None = None,
        loop: asyncio.AbstractEventLoop | None = None,
        extracting: Extracting | None = None,
    ) -> None:
        """A call on `line`, read by `extracting`; with none, one no model can read."""
        super().__init__(line, send, searching, loop)
        self._extracting = extracting

    @overload
    async def extract(
        self, schema: type[ModelT], *, instructions: str | None = None, model: str | None = None
    ) -> ModelT: ...
    @overload
    async def extract(
        self, schema: JsonObject, *, instructions: str | None = None, model: str | None = None
    ) -> JsonObject: ...
    async def extract(
        self,
        schema: type[ModelT] | JsonObject,
        *,
        instructions: str | None = None,
        model: str | None = None,
    ) -> ModelT | JsonObject:
        """Have a model read the conversation, the ones it carried on included, into an object.

        ```python
        interest = await conversation.extract(Interest, instructions="Interest in one property.")
        ```

        The request counts as one written turn of the org.

        Args:
            schema: a pydantic model (the answer is read into it) or a JSON Schema of an object.
            instructions: what to look for beside the schema: "Why they wrote, not a greeting."
            model: the model that reads, as `vendor/model`; unsaid, the platform's own.

        Raises:
            ExtractRefused: nothing read it: no key ran the model, no messages were left, or it
                would not answer by the schema.
        """
        if self._extracting is None:
            raise PinecallError(NO_GATEWAY_TO_READ)
        return read_answer(await self._extracting(asked_of(schema, instructions, model)), schema)


def nowhere(*_: object) -> None:
    """Where an offline call's commands go."""


def given(**fields: object) -> dict[str, object]:
    """The fields that were given: a field left out stays absent on the wire."""
    return {name: value for name, value in fields.items() if value is not None}
