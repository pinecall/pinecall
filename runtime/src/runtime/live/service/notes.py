"""A note an app leaves for a contact: kept, and told to the calls going on with them once it is committed."""

from dataclasses import dataclass
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from runtime.actor import Scope
from runtime.calls import service as calls
from runtime.exceptions import Conflict, NotFound
from runtime.kit.commit import run_after_commit
from runtime.kit.loops import survive
from runtime.knowledge import service as knowledge
from runtime.live.parts import LiveParts
from runtime.live.service import commands


@dataclass(frozen=True, slots=True)
class Noting:
    """A note to leave: for whom, under what key, what it holds, and for how many seconds it stands."""

    to: str
    key: str
    data: Any
    for_s: float


# A call that opens after the commit reads the note in its call.started; one going on now is told it, by
# whichever gateway runs it, once the note is there to be read: told before, a rollback would leave a
# call holding a note nobody kept.
async def note_contact(session: AsyncSession, live: LiveParts, scope: Scope, noting: Noting) -> knowledge.Note:
    """Leave a note for the contact under this key, and tell it to the calls going on with them."""
    note = await knowledge.put_note(session, scope, noting.to, noting.key, noting.data, noting.for_s, live.now)
    await _tell_after_commit(session, live, scope, note.contact, note.key, note.data)
    return note


async def list_notes(session: AsyncSession, live: LiveParts, scope: Scope, contact: str) -> list[knowledge.Note]:
    """The notes that stand for the contact, oldest written first."""
    return await knowledge.list_notes(session, scope, contact, live.now)


async def drop_note(session: AsyncSession, live: LiveParts, scope: Scope, contact: str, key: str) -> bool:
    """The contact's note under this key gone, and the calls going on with them told; whether one stood."""
    dropped = await knowledge.drop_note(session, scope, contact, key)
    if dropped:
        await _tell_after_commit(session, live, scope, next(iter(knowledge.contact_keys([contact]))), key, None)
    return dropped


async def _tell_after_commit(
    session: AsyncSession, live: LiveParts, scope: Scope, contact: str, key: str, data: Any
) -> None:
    going_on = await calls.list_open_calls_with(session, scope, {contact}, live.store.clock())
    if not going_on:
        return

    def tell() -> None:
        live.noting.spawn(_tell(live, going_on, key, data), name=f"note {key}")

    run_after_commit(session, tell)


# A call that ended in between is no call to tell: it is passed over, and the others are still told.
async def _tell(live: LiveParts, going_on: list[str], key: str, data: Any) -> None:
    for call in going_on:
        with survive("a note told to a live call", call):
            try:
                await commands.send_to_live_call(live, call, commands.CONTACT_NOTED, {"key": key, "data": data})
            except (NotFound, Conflict):
                continue
