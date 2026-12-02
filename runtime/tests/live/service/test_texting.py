"""The agent writes first: who is refused before anything is sent, the number it leaves from, WhatsApp's window."""

import re
import secrets
from dataclasses import dataclass, field
from datetime import UTC, datetime

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from runtime.actor import Actor, Scope
from runtime.calls.models.call_fact import CallFact
from runtime.calls.models.call_log_head import CallLogHead
from runtime.compliance.service import keywords
from runtime.enums import Channel, Env, KeyScope
from runtime.exceptions import Conflict, Forbidden, NotFound, ValidationError
from runtime.live.holders import Registration
from runtime.live.service import texting
from runtime.live.service.desk import Supervising
from runtime.live.service.texting import Text, Texted
from runtime.live.service.thread_contacts import FirstMessage
from runtime.telephony.repository import RouteRepository, RouteToWrite
from runtime.telephony.service import accounts
from runtime.telephony.service.whatsapp_number import WhatsappNumber
from runtime.whatsapp.service.webhook import Inbound
from runtime.wire.commands import SayVerb
from tests.conftest import Tenant, needs_the_database
from tests.live.conftest import Side

CONTACT = "+59899000001"
NOON = datetime(2026, 11, 18, 15, 0, tzinfo=UTC)


def a_key(tenant: Tenant) -> Actor:
    """A server's key of the tenant, in the sandbox."""
    return Actor(key_id="k_server", org=tenant.org, env=Env.sandbox, scopes=frozenset({KeyScope.talk}))


@pytest.fixture
async def number(sessions: async_sessionmaker[AsyncSession], tenant: Tenant) -> str:
    """A number agent front-desk answers SMS at in the sandbox."""
    number = f"+1555{secrets.randbelow(10**7):07d}"
    route = RouteToWrite(org=tenant.org, number=number, agent="front-desk", channel=Channel.sms, env=Env.sandbox)
    async with sessions.begin() as session:
        await RouteRepository(session).put(route)
    return number


@needs_the_database
@pytest.mark.usefixtures("number")
async def test_an_agent_that_answers_sms_at_no_number_writes_to_nobody(
    side: Side, sessions: async_sessionmaker[AsyncSession], tenant: Tenant
) -> None:
    """A text leaves from a number the agent answers SMS at: none, or another's, is said before anything else."""
    async with sessions() as session:
        with pytest.raises(NotFound, match="answers SMS at no number"):
            await texting.text_as_agent(
                session, side.parts, side.threads, a_key(tenant), "nobody", Text(CONTACT, "hola"), NOON
            )
        with pytest.raises(ValidationError, match="not a number agent front-desk answers SMS at"):
            asked = Text(CONTACT, "hola", shown="+15550000000")
            await texting.text_as_agent(session, side.parts, side.threads, a_key(tenant), "front-desk", asked, NOON)


@needs_the_database
@pytest.mark.usefixtures("number")
async def test_a_contact_who_stopped_the_messages_is_written_to_by_nobody_and_an_agent_nobody_holds_writes_nothing(
    side: Side, sessions: async_sessionmaker[AsyncSession], tenant: Tenant
) -> None:
    """Their STOP stands against a key too, whatever consent it brings; and with no app, no text."""
    scope = Scope(tenant.org, Env.sandbox)
    async with sessions() as session:
        with pytest.raises(Conflict, match="no app holds agent front-desk"):
            await texting.text_as_agent(
                session, side.parts, side.threads, a_key(tenant), "front-desk", Text(CONTACT, "hola"), NOON
            )
    async with sessions.begin() as session:
        await keywords.stop_writing_to(
            session, scope, CONTACT, source=keywords.TEXTED_STOP, text="STOP", call=None, by="contact"
        )
    async with sessions() as session:
        with pytest.raises(Forbidden, match="asked for no more messages"):
            await texting.text_as_agent(
                session, side.parts, side.threads, a_key(tenant), "front-desk", Text(CONTACT, "hola"), NOON
            )


@needs_the_database
@pytest.mark.usefixtures("number")
async def test_an_email_needs_its_subject_an_sms_its_words_and_an_agent_that_answers_email_at_an_address(
    side: Side, sessions: async_sessionmaker[AsyncSession], tenant: Tenant
) -> None:
    """A number and an address are told apart by the `@`; each is refused for what only the other takes."""
    refused = [
        (Text("ana@example.org", "hola"), ValidationError, "needs a `subject`"),
        (Text(CONTACT, "hola", subject="Tu turno"), ValidationError, "an SMS has no `subject`"),
        (Text(CONTACT, None), ValidationError, "an SMS needs its `text`"),
        (Text("ana@example.org", None, subject="Tu turno"), NotFound, "answers email at no address"),
    ]
    async with sessions() as session:
        for asked, error, why in refused:
            with pytest.raises(error, match=why):
                await texting.text_as_agent(session, side.parts, side.threads, a_key(tenant), "front-desk", asked, NOON)


# ── on WhatsApp, inside Meta's 24 hours ──


async def a_whatsapp_route(
    side: Side, sessions: async_sessionmaker[AsyncSession], tenant: Tenant, env: Env
) -> tuple[str, str]:
    """A number of a WhatsApp account of the tenant's that agent front-desk answers at in the env, and Meta's id."""
    number, meta_id = f"+1555{secrets.randbelow(10**7):07d}", f"10{secrets.randbelow(10**9):09d}"
    route = RouteToWrite(
        org=tenant.org, number=number, agent="front-desk", channel=Channel.whatsapp, env=env, account=meta_id
    )
    async with sessions.begin() as session:
        at_meta = WhatsappNumber(org=tenant.org, phone_number_id=meta_id, access_token="the org's token")
        await accounts.put_carrier(session, side.parts.vault, at_meta)
        await RouteRepository(session).put(route)
    return number, meta_id


async def a_conversation(
    sessions: async_sessionmaker[AsyncSession], tenant: Tenant, contact: str, heard: list[float]
) -> None:
    """A WhatsApp conversation of the contact with front-desk in production, the contact writing at these times."""
    call = f"call_{secrets.token_hex(16)}"
    async with sessions.begin() as session:
        session.add(
            CallLogHead(
                log=call,
                agent="front-desk",
                call=call,
                started_at=min(heard, default=NOON.timestamp() - 3600),
                org=tenant.org,
                env=Env.production,
                holder="",
                sealed=True,
            )
        )
        session.add(CallFact(call=call, contact=contact, channel=Channel.whatsapp.value, heard_at=heard))


@dataclass
class Opened:
    """What a WhatsApp text asked of the threads and the desk, in place of opening and saying anything."""

    contacts: list[Inbound] = field(default_factory=list[Inbound])
    firsts: list[FirstMessage] = field(default_factory=list[FirstMessage])
    said: list[tuple[str, str]] = field(default_factory=list[tuple[str, str]])


@pytest.fixture
def opened(side: Side, tenant: Tenant, monkeypatch: pytest.MonkeyPatch) -> Opened:
    """Somebody holds front-desk; the threads open nothing and the desk says nothing, each keeping what it was asked."""
    kept = Opened()
    taker = Registration(slug="front-desk", scope=Scope(tenant.org, Env.production), owner="a-socket")

    async def find_going(scope: Scope, agent: str, contact: Inbound) -> str | None:
        kept.contacts.append(contact)
        return None

    async def open_to(registration: Registration, route: object, contact: Inbound, first: FirstMessage) -> str:
        kept.firsts.append(first)
        return first.call

    async def send_verb(live: object, supervising: Supervising, verb: SayVerb) -> None:
        kept.said.append((supervising.call, verb.text))

    async def no_guard(*_args: object) -> None:
        raise AssertionError("a WhatsApp text inside the window is the contact's own conversation: no cold guard")

    def find_ring_taker(scope: Scope, slug: str, caller: str | None) -> Registration:
        return taker

    monkeypatch.setattr(side.parts.holders, "find_ring_taker", find_ring_taker)
    monkeypatch.setattr(side.threads, "find_going", find_going)
    monkeypatch.setattr(side.threads, "open_to", open_to)
    monkeypatch.setattr(texting, "send_verb", send_verb)
    monkeypatch.setattr(texting, "_guard", no_guard)
    return kept


def a_production_key(tenant: Tenant) -> Actor:
    """A server's key of the tenant, in production."""
    return Actor(key_id="k_server", org=tenant.org, env=Env.production, scopes=frozenset({KeyScope.talk}))


def on_whatsapp() -> Text:
    """A text asked on WhatsApp."""
    return Text(CONTACT, "¿Pudiste ver la ficha?", channel=Channel.whatsapp)


@needs_the_database
async def test_a_whatsapp_text_inside_the_window_goes_on_the_contacts_conversation_with_no_cold_guard(
    side: Side, sessions: async_sessionmaker[AsyncSession], tenant: Tenant, opened: Opened
) -> None:
    """Written an hour ago: the words go on the conversation from the route's number, as Meta's id of it names it."""
    number, meta_id = await a_whatsapp_route(side, sessions, tenant, Env.production)
    await a_conversation(sessions, tenant, CONTACT, [NOON.timestamp() - 30 * 3600, NOON.timestamp() - 3600])
    async with sessions() as session:
        texted = await texting.text_as_agent(
            session, side.parts, side.threads, a_production_key(tenant), "front-desk", on_whatsapp(), NOON
        )
    (contact,) = opened.contacts
    assert (contact.channel, contact.number, contact.phone_number_id, contact.caller) == (
        Channel.whatsapp,
        number,
        meta_id,
        CONTACT,
    )
    (first,) = opened.firsts
    assert texted == Texted(call=first.call, to=CONTACT, shown=number)
    assert opened.said == [(first.call, "¿Pudiste ver la ficha?")]


@needs_the_database
async def test_a_whatsapp_text_to_a_contact_who_wrote_too_long_ago_or_never_is_refused_before_anything_opens(
    side: Side, sessions: async_sessionmaker[AsyncSession], tenant: Tenant, opened: Opened
) -> None:
    await a_whatsapp_route(side, sessions, tenant, Env.production)
    key = a_production_key(tenant)
    async with sessions() as session:
        with pytest.raises(Conflict, match="never wrote to agent front-desk on WhatsApp"):
            await texting.text_as_agent(session, side.parts, side.threads, key, "front-desk", on_whatsapp(), NOON)
    await a_conversation(sessions, tenant, CONTACT, [NOON.timestamp() - 25 * 3600])
    async with sessions() as session:
        closed = f"{CONTACT} last wrote more than 24 hours ago: WhatsApp lets only a template"
        with pytest.raises(Conflict, match=re.escape(closed)):
            await texting.text_as_agent(session, side.parts, side.threads, key, "front-desk", on_whatsapp(), NOON)
    assert (opened.contacts, opened.said) == ([], [])


@needs_the_database
async def test_the_sandbox_answers_a_whatsapp_text_simulated_and_opens_nothing(
    side: Side, sessions: async_sessionmaker[AsyncSession], tenant: Tenant, opened: Opened
) -> None:
    """With no WhatsApp number there, and with one: nothing asked of Meta, no conversation, the window unasked."""
    async with sessions() as session:
        texted = await texting.text_as_agent(
            session, side.parts, side.threads, a_key(tenant), "front-desk", on_whatsapp(), NOON
        )
    assert texted == Texted(call=None, to=CONTACT, shown=None, simulated=True)
    number, _ = await a_whatsapp_route(side, sessions, tenant, Env.sandbox)
    async with sessions() as session:
        texted = await texting.text_as_agent(
            session, side.parts, side.threads, a_key(tenant), "front-desk", on_whatsapp(), NOON
        )
    assert texted == Texted(call=None, to=CONTACT, shown=number, simulated=True)
    assert (opened.contacts, opened.said) == ([], [])


@needs_the_database
async def test_a_channel_named_goes_to_a_number_and_whatsapp_takes_words_and_no_subject(
    side: Side, sessions: async_sessionmaker[AsyncSession], tenant: Tenant
) -> None:
    refused = [
        (Text("ana@example.org", "hola", channel=Channel.whatsapp), "ana@example.org is an address, and WhatsApp goes"),
        (Text("ana@example.org", "hola", channel=Channel.sms), "ana@example.org is an address, and SMS goes"),
        (Text(CONTACT, "hola", channel=Channel.email), "a text goes by SMS or WhatsApp to a number"),
        (Text(CONTACT, None, channel=Channel.whatsapp), "a WhatsApp message needs its `text`"),
        (Text(CONTACT, "hola", subject="Tu turno", channel=Channel.whatsapp), "WhatsApp, which has no `subject`"),
        (Text("5491155550134", "hola", channel=Channel.whatsapp), "not a number WhatsApp reaches"),
    ]
    async with sessions() as session:
        for asked, why in refused:
            with pytest.raises(ValidationError, match=why):
                await texting.text_as_agent(session, side.parts, side.threads, a_key(tenant), "front-desk", asked, NOON)
