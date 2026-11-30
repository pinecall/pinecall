"""A contact's notes: one per key, written over, read while they stand, by every name the contact goes by."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from runtime.actor import Scope
from runtime.exceptions import ValidationError
from runtime.knowledge.service import notes
from tests.conftest import needs_the_database

pytestmark = needs_the_database

AT = datetime(2026, 11, 30, 11, 0, tzinfo=UTC)
A_MONTH_S = 30 * 24 * 3600
NOTICE = {"cliente": "Marina Prueba", "codigo": "DAP3705152", "escribio_primero": True}


def test_a_number_and_an_address_are_named_one_way_whoever_wrote_them() -> None:
    assert notes.contact_key(" +54 9 11 5555-0199 ") == "+5491155550199"
    assert notes.contact_key("5491155550199") == "+5491155550199"
    assert notes.contact_key("Marina.Prueba@Example.com") == "marina.prueba@example.com"
    assert notes.contact_key("instagram:17841400000000001") == "instagram:17841400000000001"


async def test_a_note_stands_for_its_contact_by_any_spelling_and_is_written_over_by_key(
    sessions: async_sessionmaker[AsyncSession], scope: Scope
) -> None:
    async with sessions.begin() as session:
        await notes.put_note(session, scope, "+54 9 11 5555-0199", "aviso", NOTICE, A_MONTH_S, AT)
        await notes.put_note(session, scope, "+5491155550199", "origen", "zonaprop", A_MONTH_S, AT)
    async with sessions.begin() as session:
        assert await notes.notes_of(session, scope, ["5491155550199", None], AT) == {
            "aviso": NOTICE,
            "origen": "zonaprop",
        }
        rewritten = AT + timedelta(minutes=1)
        await notes.put_note(session, scope, "+5491155550199", "aviso", {"codigo": "DLA8572978"}, A_MONTH_S, rewritten)
    async with sessions.begin() as session:
        listed = await notes.list_notes(session, scope, "+5491155550199", AT)
    assert [(one.key, one.data) for one in listed] == [("origen", "zonaprop"), ("aviso", {"codigo": "DLA8572978"})]
    assert listed[1].until == AT + timedelta(minutes=1, seconds=A_MONTH_S)


async def test_a_note_that_ended_is_read_no_more_and_goes_with_the_next_written(
    sessions: async_sessionmaker[AsyncSession], scope: Scope
) -> None:
    async with sessions.begin() as session:
        await notes.put_note(session, scope, "+5491155550199", "aviso", NOTICE, 60, AT)
    later = AT + timedelta(minutes=2)
    async with sessions.begin() as session:
        assert await notes.notes_of(session, scope, ["+5491155550199"], later) == {}
        await notes.put_note(session, scope, "+5491155550199", "origen", "proppit", A_MONTH_S, later)
    async with sessions.begin() as session:
        assert [one.key for one in await notes.list_notes(session, scope, "+5491155550199", AT)] == ["origen"], (
            "the ended note was swept as the next was written: asked of before it ended, it is gone all the same"
        )


async def test_a_note_is_its_scopes_alone_and_dropped_by_key(
    sessions: async_sessionmaker[AsyncSession], scope: Scope
) -> None:
    async with sessions.begin() as session:
        await notes.put_note(session, scope, "ana@example.com", "pedido", {"id": 7}, A_MONTH_S, AT)
    other = Scope(scope.org, scope.env, holder="dev-someone")
    async with sessions.begin() as session:
        assert await notes.notes_of(session, other, ["ana@example.com"], AT) == {}
        assert await notes.drop_note(session, scope, "ANA@example.com", "pedido") is True
        assert await notes.drop_note(session, scope, "ana@example.com", "pedido") is False
        assert await notes.notes_of(session, scope, ["ana@example.com"], AT) == {}


@pytest.mark.parametrize(
    ("contact", "key", "data", "for_s", "said"),
    [
        ("", "aviso", 1, 60, "a note is for a contact"),
        ("+5491155550199", "", 1, 60, "a note's key is 1 to 100 characters"),
        ("+5491155550199", "aviso", "x" * 20000, 60, "16384 bytes of JSON at most"),
        ("+5491155550199", "aviso", 1, 91 * 24 * 3600, "90 days at most"),
    ],
)
async def test_a_note_too_big_too_long_or_for_nobody_is_refused(
    sessions: async_sessionmaker[AsyncSession],
    scope: Scope,
    contact: str,
    key: str,
    data: object,
    for_s: int,
    said: str,
) -> None:
    async with sessions.begin() as session:
        with pytest.raises(ValidationError, match=said):
            await notes.put_note(session, scope, contact, key, data, for_s, AT)
