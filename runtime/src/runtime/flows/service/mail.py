"""An address's received mail: each email that reached it, from the app reading it or its agent's conversations."""

from collections.abc import Mapping
from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from runtime.actor import Scope
from runtime.calls import service as calls
from runtime.enums import Channel
from runtime.flows.repository import App, EventRepository
from runtime.kit.text import a_mapping
from runtime.live import service as live
from runtime.telephony import service as telephony
from runtime.wire.base import Entry

# Each email of an agent's conversation costs a log read: the newest conversations alone are read.
MOST_CONVERSATIONS = 40


@dataclass(frozen=True, slots=True)
class Received:
    """One email that reached the address: who sent it, when, its subject and its words, and its conversation."""

    id: str
    at: float
    sender: str
    sender_name: str | None
    subject: str
    text: str
    call: str | None


# An address an app reads hands each email to it as the event `mail.received` (live/service/inboxes.py), kept
# whether or not the app heard it; one its agent answers opens a conversation, each email of the person a turn.
async def list_received(session: AsyncSession, scope: Scope, address: str, most: int) -> list[Received]:
    """The emails the org's address received in the scope's env, newest first; refused for an address it has not."""
    route = await telephony.get_number(session, scope.org, address, scope.env, Channel.email)
    if route.app is not None:
        events = await EventRepository(session).list_named(App(scope, route.app), live.MAIL_RECEIVED, most)
        return [_of_event(event.id, event.sent_at.timestamp(), event.data) for event in events]
    received: list[Received] = []
    for call in await calls.list_calls_at(session, scope, Channel.email, address, limit=MOST_CONVERSATIONS):
        received.extend(_of_conversation(call, await calls.list_entries(session, call)))
    return sorted(received, key=lambda mail: mail.at, reverse=True)[:most]


# When it reached the address is when the box read it: the sender's own `Date` is theirs to write.
def _of_event(event_id: int, sent_at: float, data: dict[str, object]) -> Received:
    return Received(
        id=f"event:{event_id}",
        at=sent_at,
        sender=_text(data.get("from")),
        sender_name=_text(data.get("from_name")) or None,
        subject=_text(data.get("subject")),
        text=_text(data.get("text")),
        call=None,
    )


def _of_conversation(call: str, entries: list[Entry]) -> list[Received]:
    started = next((entry for entry in entries if entry.type == "call.started"), None)
    if started is None:
        return []
    caller = _mapping(started.data.get("caller"))
    metadata = _mapping(started.data.get("metadata"))
    outbound = started.data.get("direction") == "outbound"
    sender = _text(caller.get("email")) or _text(started.data.get("to" if outbound else "from"))
    return [
        Received(
            id=f"{call}#{entry.seq}",
            at=entry.ts,
            sender=sender,
            sender_name=_text(caller.get("name")) or None,
            subject=_text(metadata.get("subject")),
            text=_text(entry.data.get("text")),
            call=call,
        )
        for entry in entries
        if entry.type == "turn.user" and not entry.ephemeral and _text(entry.data.get("text")).strip() != ""
    ]


def _text(value: object) -> str:
    return value if isinstance(value, str) else ""


def _mapping(value: object) -> Mapping[str, object]:
    return value if a_mapping(value) else {}
