"""Contact notes over HTTP: what an app leaves for whoever writes or calls from a number or an address."""

from fastapi import APIRouter

from runtime.live import schemas
from runtime.live.auth import NotesKey, TheLive
from runtime.live.service import notes
from runtime.postgres import Session

router = APIRouter()


# Written over by key; a call going on with the contact is told it at once, and the next one opens with it.
@router.put("/v1/contacts/{contact}/notes/{key}")
async def put_note(
    contact: str, key: str, body: schemas.NoteRequest, actor: NotesKey, live: TheLive, session: Session
) -> schemas.NoteRow:
    """Leave a note for the contact under this key, until `for_s` seconds from now."""
    noted = await notes.note_contact(session, live, actor.scope, notes.Noting(contact, key, body.data, body.for_s))
    return schemas.NoteRow.of(noted)


@router.get("/v1/contacts/{contact}/notes")
async def list_notes(contact: str, actor: NotesKey, live: TheLive, session: Session) -> schemas.NoteList:
    """The notes that stand for the contact, oldest written first."""
    found = await notes.list_notes(session, live, actor.scope, contact)
    return schemas.NoteList(notes=[schemas.NoteRow.of(one) for one in found])


# Zero is an answer, not a 404: the note is gone either way.
@router.delete("/v1/contacts/{contact}/notes/{key}")
async def drop_note(contact: str, key: str, actor: NotesKey, live: TheLive, session: Session) -> schemas.NoteDropped:
    """The note under this key gone, and the calls going on with the contact told."""
    return schemas.NoteDropped(dropped=await notes.drop_note(session, live, actor.scope, contact, key))
