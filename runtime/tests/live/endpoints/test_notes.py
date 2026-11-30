"""Contact notes end to end: left before a chat, a call opens with them; left during one, the call is told at once."""

import asyncio
import json
import secrets
import time
from urllib.parse import quote

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from runtime.calls.models import CallFact
from tests.conftest import Gateway, Tenant, holding, needs_the_services, received, say_the_opening

CONTACT = "+14155550198"
# The log's writer files a call under its contact with the batch it writes: a moment after its entries.
FILED_WITHIN_S = 5.0
NOTICE = {"cliente": "Marina Prueba", "codigo": "DAP3705152"}


# An erasure waits for the contact's call to end: the chat closed, and the seal comes a moment after.
async def _erased_once_the_call_ended(gateway: Gateway, tenant: Tenant) -> httpx.Response:
    deadline = time.monotonic() + FILED_WITHIN_S
    while True:
        erased = await gateway.http.delete(f"/v1/contacts/{quote(CONTACT)}", headers=tenant.person)
        if erased.status_code != 409 or time.monotonic() > deadline:
            return erased
        await asyncio.sleep(0.05)


async def _filed_under_its_contact(sessions: async_sessionmaker[AsyncSession], call: str) -> None:
    deadline = time.monotonic() + FILED_WITHIN_S
    while True:
        async with sessions.begin() as session:
            filed = await session.scalar(select(CallFact.contact).where(CallFact.call == call))
        if filed == CONTACT:
            return
        assert time.monotonic() < deadline, f"call {call} was never filed under {CONTACT}"
        await asyncio.sleep(0.05)


@needs_the_services
async def test_a_call_opens_with_what_was_noted_for_its_contact_and_hears_a_note_left_while_it_runs(
    gateway: Gateway, tenant: Tenant, sessions: async_sessionmaker[AsyncSession]
) -> None:
    agent = f"notes-{secrets.token_hex(4)}"  # a slug is one org's, and tests of other orgs run beside it
    noted = await gateway.http.put(
        f"/v1/contacts/{quote(CONTACT)}/notes/aviso", json={"data": NOTICE, "for_s": 3600}, headers=tenant.server
    )
    assert noted.status_code == 200, noted.text
    assert noted.json()["contact"] == CONTACT
    async with (
        holding(gateway, tenant, agent) as app,
        gateway.socket(f"/v1/chat?agent={agent}&contact={quote(CONTACT)}", tenant.server) as chat,
    ):
        started = await received(chat, "call.started")
        call = str(started["call"])
        await say_the_opening(app, agent, call)
        assert started["data"]["notes"] == {"aviso": NOTICE}
        await chat.send(json.dumps({"text": "hola"}))
        await received(chat, "turn.agent")
        await _filed_under_its_contact(sessions, call)
        await gateway.http.put(
            f"/v1/contacts/{quote(CONTACT)}/notes/origen", json={"data": "zonaprop", "for_s": 60}, headers=tenant.server
        )
        told = await received(chat, "contact.noted")
        assert told["data"] == {"key": "origen", "data": "zonaprop"}
        dropped = await gateway.http.delete(f"/v1/contacts/{quote(CONTACT)}/notes/origen", headers=tenant.server)
        assert dropped.json() == {"dropped": True}
        assert (await received(chat, "contact.noted"))["data"] == {"key": "origen", "data": None}
    listed = (await gateway.http.get(f"/v1/contacts/{quote(CONTACT)}/notes", headers=tenant.server)).json()
    assert [one["key"] for one in listed["notes"]] == ["aviso"]
    erased = await _erased_once_the_call_ended(gateway, tenant)
    assert erased.status_code == 200, erased.text
    assert (await gateway.http.get(f"/v1/contacts/{quote(CONTACT)}/notes", headers=tenant.server)).json() == {
        "notes": []
    }, "an erasure of the contact takes its notes"


@needs_the_services
async def test_a_note_too_long_lived_is_refused_at_the_door(gateway: Gateway, tenant: Tenant) -> None:
    refused = await gateway.http.put(
        f"/v1/contacts/{quote(CONTACT)}/notes/aviso", json={"data": 1, "for_s": 91 * 24 * 3600}, headers=tenant.server
    )
    assert refused.status_code == 422, refused.text
