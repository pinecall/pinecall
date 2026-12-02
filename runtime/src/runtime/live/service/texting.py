"""The agent writes first: an SMS or an email past the guards a dial passes, or WhatsApp in Meta's 24 hours."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from runtime.actor import Actor, Scope
from runtime.agents import service as agents
from runtime.calls import service as calls
from runtime.calls.context import new_call_id
from runtime.compliance import service as compliance
from runtime.enums import Channel, Env
from runtime.exceptions import Conflict, Forbidden, NotFound, ValidationError
from runtime.kit.text import Json, parse_email
from runtime.live.holders import NoApp
from runtime.live.parts import LiveParts
from runtime.live.service.desk import Supervising, send_verb
from runtime.live.service.dialing import INSTRUCTION
from runtime.live.service.templating import E164
from runtime.live.service.thread_contacts import FirstMessage
from runtime.live.service.whatsapp import WINDOW_S, Threads
from runtime.providers import service as providers
from runtime.telephony import service as telephony
from runtime.telephony.models import Route
from runtime.whatsapp import service as whatsapp
from runtime.wire.commands import SayVerb
from runtime.wire.parts import Supervisor

# What each channel's refusals name it by, and what the agent answers at on it.
_SAID = {
    Channel.sms: ("SMS", "number", "a number"),
    Channel.email: ("email", "address", "an address"),
    Channel.whatsapp: ("WhatsApp", "number", "a number"),
}


@dataclass(frozen=True, slots=True)
class Text:
    """What a key asks a text with: the contact, the words, the number or address it is sent from, the consent.

    An email's alone: its subject, and its words, which the agent writes itself when none are given.
    `metadata` and `instruction` are a dial's: what the call.started carries, what the call is for.
    `channel`: SMS or WhatsApp for a number; None is an email to an address and an SMS to a number.
    """

    to: str
    text: str | None
    shown: str | None = None
    consent: compliance.Consent | None = None
    subject: str | None = None
    metadata: Mapping[str, Json] = field(default_factory=dict[str, Json])
    instruction: str | None = None
    channel: Channel | None = None


@dataclass(frozen=True, slots=True)
class Texting:
    """A text asked for: the scope, the agent, what is asked, who asked and when."""

    scope: Scope
    agent: str
    asked: Text
    by: Supervisor
    at: datetime
    # The contact is the asker's own verified phone: a test, held to no contact's hours.
    own_phone: bool = False


@dataclass(frozen=True, slots=True)
class Texted:
    """A text said on its conversation: the call it is, the contact, and the number or address it left from.

    `simulated`: a WhatsApp message the sandbox answered. Nothing was asked of Meta, no conversation was
    opened (`call` is None), and `shown` is None when the agent answers WhatsApp at no number there.
    """

    call: str | None
    to: str
    shown: str | None
    simulated: bool = False


# Asked with a key, for one of its agents, as a dial is.
async def text_as_agent(
    session: AsyncSession, live: LiveParts, threads: Threads, actor: Actor, slug: str, text: Text, at: datetime
) -> Texted:
    """Send the contact one SMS or email as the agent for whoever holds the key; the call it was said on."""
    by = Supervisor(id=actor.asked_by, name=None if actor.person is None else actor.person.name)
    own_phone = text.to in live.holders.phones_of(actor.env, actor.asked_by)
    return await send_text(session, live, threads, Texting(actor.scope, slug, text, by, at, own_phone))


# A contact who asked for no more messages is written to by nobody, in either env: only their own
# START lifts it. A conversation that has idle time left is the contact's own doing, and the text is
# one more message of it; a cold one passes every guard a dial does (a stranger, the consent, the
# hours, the pace), on one row of the same ledger: under the TCPA a text is a call. The words are
# said as a supervisor's are, so the log names who asked, and they reach the contact by the
# conversation's own reply tap. An email always opens a thread of its own, keyed by the id its first
# message goes out under, so the contact's reply lands on this call; with no words given the agent
# writes that first email itself, as a dialled call with no greeting opens.
async def send_text(session: AsyncSession, live: LiveParts, threads: Threads, texting: Texting) -> Texted:
    """Send the contact one SMS or email as the agent, on the conversation going or a new one; the call said on."""
    scope, slug, text = texting.scope, texting.agent, texting.asked
    channel, to = _channel_of(text)
    if channel is Channel.whatsapp:
        return await _send_on_whatsapp(session, live, threads, texting, to)
    route = await _find_route_shown(session, scope, slug, channel, text.shown)
    if await compliance.refuses_messages(session, scope, to):
        raise Forbidden(f"{to} asked for no more messages: only their own START lifts it")
    registration = live.holders.find_ring_taker(scope, slug, to)
    if registration is None:
        raise Conflict(f"{NoApp(slug)}: what they answer would reach no app")
    contact = _contact_of(route, to, channel, text.subject)
    going = await threads.find_going(registration.scope, slug, contact)
    call = going or new_call_id()
    if going is None:
        zone = await _zone_of(session, scope, slug) if channel.is_by_email else None
        await _guard(session, live, texting, _Reached(to, route.number or "", channel, zone), call)
    metadata = {**text.metadata, **({INSTRUCTION: text.instruction} if text.instruction else {})}
    first = FirstMessage(call, metadata, opens_itself=text.text is None)
    call = await threads.open_to(registration, route, contact, first)
    if text.text is not None:
        await send_verb(live, Supervising(call, texting.by), SayVerb(text=text.text))
    return Texted(call=call, to=to, shown=route.number or "")


# WhatsApp lets a business write freely only within 24 hours of the contact's last message, so the words
# go only to a contact who wrote to the agent there that recently. That is the contact's own conversation
# going on, as a text on a conversation still open is: the cold guards of a dial (the hours, the pace, the
# consent) are not asked, as they are not of a reply. The sandbox asks nothing of Meta, as for a template
# (`templating.send_template`): it answers as production would, marked `simulated`, and opens nothing,
# Meta's window included, which is Meta's to hold.
async def _send_on_whatsapp(
    session: AsyncSession, live: LiveParts, threads: Threads, texting: Texting, to: str
) -> Texted:
    scope, slug, text = texting.scope, texting.agent, texting.asked
    if await compliance.refuses_messages(session, scope, to):
        raise Forbidden(f"{to} asked for no more messages: only their own START lifts it")
    routes = await telephony.list_routes(session, scope.org, scope.env, agent=slug, channel=Channel.whatsapp)
    simulated = scope.env is Env.sandbox
    if not routes and simulated:
        return Texted(call=None, to=to, shown=None, simulated=True)
    route = _pick_route(routes, scope, slug, Channel.whatsapp, text.shown)
    if simulated:
        return Texted(call=None, to=to, shown=route.number, simulated=True)
    registration = live.holders.find_ring_taker(scope, slug, to)
    if registration is None:
        raise Conflict(f"{NoApp(slug)}: what they answer would reach no app")
    last = await calls.find_last_heard(session, registration.scope, slug, to, Channel.whatsapp)
    if last is None:
        raise Conflict(f"{to} never wrote to agent {slug} on WhatsApp: WhatsApp lets only a template reach them")
    if texting.at.timestamp() - last >= WINDOW_S:
        raise Conflict(f"{to} last wrote more than 24 hours ago: WhatsApp lets only a template reach them now")
    contact = _contact_of(route, to, Channel.whatsapp, None)
    going = await threads.find_going(registration.scope, slug, contact)
    metadata = {**text.metadata, **({INSTRUCTION: text.instruction} if text.instruction else {})}
    call = await threads.open_to(registration, route, contact, FirstMessage(going or new_call_id(), metadata))
    await send_verb(live, Supervising(call, texting.by), SayVerb(text=text.text or ""))
    return Texted(call=call, to=to, shown=route.number or "")


@dataclass(frozen=True, slots=True)
class _Reached:
    to: str
    shown: str
    channel: Channel
    zone: str | None


async def _guard(session: AsyncSession, live: LiveParts, texting: Texting, reached: _Reached, call: str) -> None:
    scope, text = texting.scope, texting.asked
    ask = compliance.DialAsk(
        scope,
        texting.agent,
        reached.to,
        reached.shown,
        texting.by.id,
        call,
        texting.at,
        own_phone=texting.own_phone,
        consent=text.consent,
        channel=reached.channel,
        zone=reached.zone,
    )

    async def has_reached(destination: str) -> bool:
        return await calls.has_reached(session, scope.org, scope.env, destination)

    await compliance.guard_dial(session, live.sessions, ask, has_reached)


# A number and an address are told apart by the `@`. An address is lowercased, as the inbox reads
# its sender, and its thread needs a subject; words are what an SMS and a WhatsApp message are, and the
# agent's own opening is an email's alone. A channel named is SMS or WhatsApp, each to a number.
def _channel_of(text: Text) -> tuple[Channel, str]:
    match text.channel:
        case None:
            pass
        case Channel.sms | Channel.whatsapp as named:
            if "@" in text.to:
                raise ValidationError(f"{text.to} is an address, and {_SAID[named][0]} goes to a number")
            if named is Channel.whatsapp:
                return Channel.whatsapp, _whatsapp_to(text)
        case other:
            raise ValidationError(f"a text goes by SMS or WhatsApp to a number, or by email to an address, not {other}")
    if "@" in text.to:
        if not (text.subject or "").strip():
            raise ValidationError("an email needs a `subject`: it is the thread's, and every reply's after it")
        return Channel.email, parse_email(text.to)
    if text.subject is not None:
        raise ValidationError(f"{text.to} is a number, and an SMS has no `subject`: only an email to an address does")
    if text.text is None:
        raise ValidationError("an SMS needs its `text`: only an email's first words are the agent's own to write")
    return Channel.sms, text.to


def _whatsapp_to(text: Text) -> str:
    if text.subject is not None:
        raise ValidationError(f"{text.to} is written to on WhatsApp, which has no `subject`: only an email has one")
    if text.text is None:
        raise ValidationError("a WhatsApp message needs its `text`: only an email's first words are the agent's own")
    if E164.fullmatch(text.to) is None:
        raise ValidationError(f"{text.to} is not a number WhatsApp reaches: +, the country's code, the number")
    return text.to


# The number or address named, when the agent answers on the channel there; else the first it does.
async def _find_route_shown(
    session: AsyncSession, scope: Scope, slug: str, channel: Channel, shown: str | None
) -> Route:
    routes = await telephony.list_routes(session, scope.org, scope.env, agent=slug, channel=channel)
    return _pick_route(routes, scope, slug, channel, shown)


def _pick_route(routes: Sequence[Route], scope: Scope, slug: str, channel: Channel, shown: str | None) -> Route:
    said, at, one_of = _SAID[channel]
    if not routes:
        raise NotFound(
            f"agent {slug} answers {said} at no {at} in the {scope.env}: "
            f"`pinecall numbers import <{at}> --agent {slug} --channel {channel.value}` gives it one"
        )
    route = next((one for one in routes if shown in (None, one.number)), None)
    if route is None:
        raise ValidationError(f"{shown} is not {one_of} agent {slug} answers {said} at in the {scope.env}")
    return route


# The zone an address's hours are kept in: its agent's own, as its settings set it over its class.
async def _zone_of(session: AsyncSession, scope: Scope, slug: str) -> str | None:
    try:
        whole = (await agents.agent_of(session, scope, slug)).whole
    except agents.NoSuchAgent:
        return None
    catalog = await providers.get_catalog(session)
    return (await agents.resolve_for_call(session, whole, scope, catalog)).declaration.timezone


# The contact as a message of theirs would name them: what keys their thread and says who is written
# to. An email's thread is a new one, named by the `Message-ID` its first email goes out under.
# On WhatsApp the account the route names is Meta's id of our number, which a message of theirs carries and
# the number's token is found by.
def _contact_of(route: Route, to: str, channel: Channel, subject: str | None) -> whatsapp.Inbound:
    first = telephony.new_message_id(route.number or "") if channel.is_by_email else ""
    return whatsapp.Inbound(
        number=route.number or "",
        phone_number_id=(route.account or "") if channel is Channel.whatsapp else "",
        wa_id=to.lstrip("+"),
        name=None,
        message_id=first,
        kind="text",
        text=None,
        channel=channel,
        subject=None if subject is None else subject.strip(),
        thread=first,
    )
