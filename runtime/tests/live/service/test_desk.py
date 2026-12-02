"""A supervise verb as the gateway sends it to a live call, and to an open conversation no gateway runs."""

from typing import TYPE_CHECKING, cast

import pytest

from runtime.exceptions import NotFound
from runtime.live.service import desk
from runtime.live.service.desk import as_sent
from runtime.wire.commands import SayVerb, SupervisorVerb, TakeoverVerb
from runtime.wire.parts import Supervisor

if TYPE_CHECKING:
    from runtime.live.parts import LiveParts


def test_a_verb_the_gateway_writes_itself_is_sent_with_its_name() -> None:
    """A `say` made with its text alone is read as a `say` by the call it is sent to."""
    sent = as_sent(Supervisor(id="m_1", name="Ana"), SayVerb(text="Un momento, por favor."))
    assert sent["verb"] == {"verb": "say", "text": "Un momento, por favor."}
    read = SupervisorVerb.model_validate(sent)
    assert isinstance(read.verb, SayVerb) and read.by.id == "m_1"


async def test_a_verb_to_an_open_conversation_nobody_runs_takes_it_up_and_is_sent_again(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A WhatsApp thread between two messages runs on no gateway: the verb serves it again here, then reaches it."""
    sent: list[str] = []

    async def send(_live: object, call: str, _kind: str, _data: object) -> None:
        sent.append(call)
        if len(sent) == 1:
            raise NotFound(f"no call {call} in this key's org and env")

    monkeypatch.setattr(desk.commands, "send_to_live_call", send)
    threads = _Threads(serves=True)
    await desk.send_verb(cast("LiveParts", None), _supervising(), TakeoverVerb(), threads)
    assert threads.asked == ["call_1"] and sent == ["call_1", "call_1"]


async def test_a_verb_to_a_call_nobody_can_serve_again_still_says_no_call(monkeypatch: pytest.MonkeyPatch) -> None:
    """A conversation over, held elsewhere or no thread at all: the verb's refusal stands, and nothing is sent twice."""

    async def send(_live: object, call: str, _kind: str, _data: object) -> None:
        raise NotFound(f"no call {call} in this key's org and env")

    monkeypatch.setattr(desk.commands, "send_to_live_call", send)
    with pytest.raises(NotFound):
        await desk.send_verb(cast("LiveParts", None), _supervising(), TakeoverVerb(), _Threads(serves=False))
    with pytest.raises(NotFound):
        await desk.send_verb(cast("LiveParts", None), _supervising(), TakeoverVerb())


class _Threads:
    def __init__(self, *, serves: bool) -> None:
        self.serves = serves
        self.asked: list[str] = []

    async def serve_again(self, call: str) -> bool:
        self.asked.append(call)
        return self.serves


def _supervising() -> desk.Supervising:
    return desk.Supervising("call_1", Supervisor(id="m_1", name="Ana"))
