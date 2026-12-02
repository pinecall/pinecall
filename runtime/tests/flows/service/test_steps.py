"""A text step as the live side is asked it: the channel it names, and what its answer says of the sandbox."""

from typing import cast

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from runtime.actor import Scope
from runtime.enums import Channel, Env
from runtime.exceptions import Conflict, ValidationError
from runtime.flows.repository import App
from runtime.flows.service.steps import (  # pyright: ignore[reportPrivateUsage]
    Dial,
    Extract,
    LiveSide,
    Note,
    SendTemplate,
    _text,
)
from runtime.kit.text import JsonObject
from runtime.live import service as live
from runtime.wire.flows import TextStep
from runtime.wire.parts import Supervisor

APP = App(Scope("an-org", Env.sandbox), "brightside")
NOBODY = cast("AsyncSession", None)


class Holding:
    """Somebody holds every agent."""

    def find_serving(self, scope: Scope, slug: str) -> object | None:
        """A socket for any agent."""
        del scope, slug
        return object()


def a_side(answer: live.Texted | Exception, asked: list[live.Texting]) -> LiveSide:
    """A live side whose text answers this, keeping what it was asked; nothing else of it is reached."""

    async def text(session: AsyncSession, texting: live.Texting) -> live.Texted:
        del session
        asked.append(texting)
        if isinstance(answer, Exception):
            raise answer
        return answer

    async def unreached(*_args: object) -> object:
        raise AssertionError("a text step reaches the text alone")

    return LiveSide(
        Holding(),
        cast("Dial", unreached),
        text,
        cast("SendTemplate", unreached),
        cast("Extract", unreached),
        cast("Note", unreached),
    )


async def step_of(side: LiveSide, asked: JsonObject) -> JsonObject:
    """What a text step asking this came to."""
    return await _text(NOBODY, side, APP, TextStep.parse(asked, "a text step"), "k_server")


async def test_a_text_with_no_channel_asks_as_it_did_and_answers_no_simulated_key() -> None:
    asked: list[live.Texting] = []
    side = a_side(live.Texted(call="call_1", to="+5491155550134", shown="+15550000000"), asked)
    answer = await step_of(side, {"agent": "reminder", "to": "+5491155550134", "text": "Hola"})
    assert answer == {"sent": True, "call": "call_1", "from": "+15550000000"}
    (texting,) = asked
    assert (texting.asked.channel, texting.by) == (None, Supervisor(id="k_server", name=None))


async def test_a_whatsapp_text_names_its_channel_and_the_sandbox_answers_it_simulated() -> None:
    asked: list[live.Texting] = []
    side = a_side(live.Texted(call=None, to="+5491155550134", shown="+15550000000", simulated=True), asked)
    words = {"agent": "reminder", "to": "+5491155550134", "text": "¿Pudiste ver la ficha?", "channel": "whatsapp"}
    answer = await step_of(side, words)
    assert answer == {"sent": True, "call": None, "from": "+15550000000", "simulated": True}
    assert asked[0].asked.channel is Channel.whatsapp


async def test_a_closed_window_is_the_steps_answer_and_a_channel_it_does_not_know_is_refused() -> None:
    closed = "+5491155550134 last wrote more than 24 hours ago: WhatsApp lets only a template reach them now"
    side = a_side(Conflict(closed), [])
    words = {"agent": "reminder", "to": "+5491155550134", "text": "Hola", "channel": "whatsapp"}
    assert await step_of(side, words) == {"sent": False, "refused": "Conflict", "message": closed}
    with pytest.raises(ValidationError, match="a text step"):
        TextStep.parse({**words, "channel": "telegram"}, "a text step")
