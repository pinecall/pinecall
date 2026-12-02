"""Who a written conversation is with, as its `call.started` names them, and how one the agent opens begins."""

import logging
from collections.abc import Mapping
from dataclasses import dataclass, field

from sqlalchemy.ext.asyncio import AsyncSession

from runtime.actor import Scope
from runtime.calls.context import Contact
from runtime.enums import Channel, Direction
from runtime.kit.text import Json
from runtime.live.peers import ThreadKey
from runtime.telephony import service as telephony
from runtime.telephony.models import Route as RouteRow
from runtime.whatsapp import service as whatsapp
from runtime.wire.base import Entry

logger = logging.getLogger(__name__)


# The agent writes first (`texting`): the call it opens, what its call.started carries beside the
# thread's own (an email's thread and subject win), and whether the model words its opening.
@dataclass(frozen=True, slots=True)
class FirstMessage:
    """A conversation the agent opens: its call, its metadata, and whether it words its opening itself."""

    call: str
    metadata: Mapping[str, Json] = field(default_factory=dict[str, Json])
    opens_itself: bool = False
    # The words the contact already reads (a WhatsApp template carried them): the turn that says them
    # is on the call and sent by nobody.
    said: str | None = None


# The contact of a written conversation, as their message would name them, read off its `call.started`:
# our number or Page, their number or Meta's id of them, the channel. None for a call that is no thread.
def contact_in(started: Entry) -> whatsapp.Inbound | None:
    """The contact a conversation's `call.started` names, as their message would; None for no thread."""
    data = started.data
    try:
        channel = Channel(str(data.get("channel")))
    except ValueError:
        return None
    if not channel.is_a_thread:
        return None
    outbound = data.get("direction") == Direction.outbound.value
    ours, theirs = (data.get("from"), data.get("to")) if outbound else (data.get("to"), data.get("from"))
    if not isinstance(ours, str) or not isinstance(theirs, str):
        return None
    if channel.is_by_meta_id:
        wa_id = theirs.removeprefix(f"{channel.value}:")
    else:
        wa_id = theirs if channel.is_by_email else theirs.lstrip("+")
    return whatsapp.Inbound(
        number=ours, phone_number_id="", wa_id=wa_id, name=None, message_id="", kind="text", text=None, channel=channel
    )


def thread_key(scope: Scope, inbound: whatsapp.Inbound | whatsapp.Receipt) -> ThreadKey:
    """The key of the thread a message or a receipt belongs to."""
    return ThreadKey(scope.org, scope.env, inbound.number, inbound.wa_id, inbound.channel, inbound.thread)


# Text, the words of a button or a list row, and a voice note are read; an image, a sticker, a
# location carry nothing the model is given.
async def find_route(session: AsyncSession, inbound: whatsapp.Inbound) -> RouteRow | None:
    """The route a message reaches; None, said in the log, when it carries nothing read or nobody answers there."""
    if not inbound.text and inbound.media_id is None:
        logger.warning(
            "whatsapp: a %s to %s was dropped: only words and voice notes are read",
            inbound.kind or "message",
            inbound.number,
        )
        return None
    route = await telephony.find_route_at(session, inbound.channel, inbound.number)
    if route is None:
        logger.warning(
            "%s: nobody answers %s: `pinecall numbers import %s --channel %s` routes it",
            inbound.channel.value,
            inbound.number,
            inbound.number,
            inbound.channel.value,
        )
    return route


# Who wrote, as the call names them: their email address, Meta's id of them on the account written
# to, or their phone number.
def contact_of(inbound: whatsapp.Inbound) -> Contact:
    """Who wrote, as the call names them."""
    if inbound.channel.is_by_email:
        return Contact(email=inbound.caller, name=inbound.name)
    if inbound.channel.is_by_meta_id:
        return Contact(external_id=inbound.caller, name=inbound.name)
    return Contact(phone=inbound.caller, name=inbound.name)
