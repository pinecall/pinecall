"""The contact_notes table: what an app left for a contact, one row per key, read while it stands."""

from collections.abc import Collection, Sequence
from datetime import datetime
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert

from runtime.actor import Scope
from runtime.kit.repository import Repository
from runtime.knowledge.models import ContactNote


class NoteRepository(Repository[ContactNote]):
    """A contact's notes in one scope: written over by key, read while they stand, dropped, swept once ended."""

    model = ContactNote

    async def put(self, scope: Scope, contact: str, key: str, data: Any, at: datetime, until: datetime) -> None:
        """The note under this key, written over whatever stood there."""
        written = insert(ContactNote).values(
            org=scope.org,
            env=scope.env,
            holder=scope.holder,
            contact=contact,
            key=key,
            data=data,
            written_at=at,
            until=until,
        )
        await self.session.execute(
            written.on_conflict_do_update(
                index_elements=["org", "env", "holder", "contact", "key"],
                set_={"data": written.excluded.data, "written_at": at, "until": until},
            )
        )

    async def list_standing(self, scope: Scope, contacts: Collection[str], at: datetime) -> Sequence[ContactNote]:
        """The notes of any of these contacts that stand at this hour, oldest written first."""
        if not contacts:
            return []
        return await self.all(
            select(ContactNote)
            .where(
                ContactNote.org == scope.org,
                ContactNote.env == scope.env,
                ContactNote.holder == scope.holder,
                ContactNote.contact.in_(contacts),
                ContactNote.until > at,
            )
            .order_by(ContactNote.written_at)
        )

    async def drop(self, scope: Scope, contact: str, key: str) -> bool:
        """The note under this key gone; whether one stood there."""
        found = await self.session.execute(
            delete(ContactNote)
            .where(
                ContactNote.org == scope.org,
                ContactNote.env == scope.env,
                ContactNote.holder == scope.holder,
                ContactNote.contact == contact,
                ContactNote.key == key,
            )
            .returning(ContactNote.key)
        )
        return found.first() is not None

    async def sweep(self, scope: Scope, contact: str, at: datetime) -> None:
        """The contact's notes that ended, gone: a note is read only while it stands, and kept no longer."""
        await self.session.execute(
            delete(ContactNote).where(
                ContactNote.org == scope.org,
                ContactNote.env == scope.env,
                ContactNote.holder == scope.holder,
                ContactNote.contact == contact,
                ContactNote.until <= at,
            )
        )
