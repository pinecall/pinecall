"""Contact notes: what an app leaves for whoever writes or calls from a number or an address, read while it stands."""

import json
import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from runtime.actor import Scope
from runtime.exceptions import ValidationError
from runtime.knowledge.repository.notes import NoteRepository

# A note is a run's result in size, and stands as long as a flow may wait.
MOST_BYTES = 16384
LONGEST = timedelta(days=90)
MOST_KEY = 100

# A number as people write it: a + at most, digits, and the spaces, dots, dashes and brackets between them.
_A_NUMBER = re.compile(r"^\+?[\d\s().-]{7,}$")


@dataclass(frozen=True, slots=True)
class Note:
    """One note as it stands: its contact, its key, its data, and when it was written and ends."""

    contact: str
    key: str
    data: Any
    written_at: datetime
    until: datetime


def contact_key(contact: str) -> str:
    """The contact as notes name it: a number in E.164, an address lowercased, anything else as it was given."""
    said = contact.strip()
    if "@" in said:
        return said.lower()
    if _A_NUMBER.match(said):
        return "+" + re.sub(r"\D", "", said)
    return said


def contact_keys(named: Iterable[str | None]) -> set[str]:
    """Every name a contact goes by, as notes name them: the caller, the contact's phone and address."""
    return {contact_key(one) for one in named if one and one.strip()}


def _check(contact: str, key: str, data: Any, for_s: float) -> tuple[str, str]:
    contact = contact_key(contact)
    if not contact:
        raise ValidationError("a note is for a contact: a number, an address, or Meta's id of a sender")
    if not key or len(key) > MOST_KEY:
        raise ValidationError(f"a note's key is 1 to {MOST_KEY} characters")
    if len(json.dumps(data)) > MOST_BYTES:
        raise ValidationError(f"a note's data is {MOST_BYTES} bytes of JSON at most")
    if not 0 < for_s <= LONGEST.total_seconds():
        raise ValidationError(f"a note stands for more than nothing and {LONGEST.days} days at most")
    return contact, key


async def put_note(
    session: AsyncSession, scope: Scope, contact: str, key: str, data: Any, for_s: float, at: datetime
) -> Note:
    """The note under this key for the contact, written over the one before; the notes that ended go with it."""
    contact, key = _check(contact, key, data, for_s)
    until = at + timedelta(seconds=for_s)
    notes = NoteRepository(session)
    await notes.sweep(scope, contact, at)
    await notes.put(scope, contact, key, data, at, until)
    return Note(contact, key, data, at, until)


async def notes_of(session: AsyncSession, scope: Scope, contacts: Iterable[str | None], at: datetime) -> dict[str, Any]:
    """What stands for a contact by every name it goes by, key by key; of two names' notes, the newer wins."""
    found = await NoteRepository(session).list_standing(scope, contact_keys(contacts), at)
    return {one.key: one.data for one in found}


async def list_notes(session: AsyncSession, scope: Scope, contact: str, at: datetime) -> list[Note]:
    """The notes that stand for one contact, oldest written first."""
    found = await NoteRepository(session).list_standing(scope, {contact_key(contact)}, at)
    return [Note(one.contact, one.key, one.data, one.written_at, one.until) for one in found]


async def drop_note(session: AsyncSession, scope: Scope, contact: str, key: str) -> bool:
    """The note under this key gone; whether one stood there."""
    return await NoteRepository(session).drop(scope, contact_key(contact), key)
