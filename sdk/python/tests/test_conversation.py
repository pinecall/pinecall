"""A written call opens where the contact's last conversation left it; `on_end` reads all of it."""

from collections.abc import AsyncIterator
from typing import cast

import pytest
from pydantic import BaseModel
from typing_extensions import override

from pinecall import Agent, CallWorld, Conversation
from pinecall._calls import Call
from pinecall._conversation import carried_of
from pinecall.bridge import mount
from pinecall.call import nowhere
from pinecall.client import Client
from pinecall.wire._names import JsonObject
from tests.fakes.gateway import KEY, FakeGateway

SLUG = "desk"
CALL = "CA_1"
STARTED: JsonObject = {
    "channel": "whatsapp",
    "direction": "inbound",
    "from": "+5491100000000",
    "to": SLUG,
    "caller": None,
    "started_at": 1.0,
}
ENDED: JsonObject = {"reason": "timeout", "ended_by": "platform", "ended_at": 2.0, "duration_s": 9}


class Interest(BaseModel):
    """What the contact was interested in."""

    interested: bool
    property: str | None = None


class Desk(Agent):
    """Atiendes consultas por propiedades."""

    passed: list[str] = []  # noqa: RUF012 - a field's default, copied per instance
    interest: str | None = None

    @override
    def on_call(self, call: CallWorld) -> None:
        """Say what it found the state in."""
        self.log("on_call.saw", {"passed": self.passed})

    @override
    async def on_end(self, conversation: Conversation) -> None:
        """Keep the property the contact was interested in."""
        read = await conversation.extract(Interest, instructions="Interest in one property.")
        if read.interested:
            self.interest = read.property or "some property"


@pytest.fixture
async def desk(gateway: FakeGateway) -> AsyncIterator[Client]:
    client = Client(gateway.url, KEY)
    mount(Desk, client, slug=SLUG)
    await client.connect()
    yield client
    await client.close()


def sent(gateway: FakeGateway, type_: str) -> list[dict[str, object]]:
    return [cast("dict[str, object]", one["data"]) for one in gateway.commands_of(type_)]


def logged(gateway: FakeGateway, name: str) -> list[object]:
    return [one["data"] for one in sent(gateway, "call.log") if one["name"] == name]


async def started(gateway: FakeGateway, medium: str) -> None:
    await gateway.emit(SLUG, CALL, "call.started", STARTED | {"medium": medium})
    await gateway.until(lambda: bool(gateway.commands_of("state.set")))


async def ended(gateway: FakeGateway) -> None:
    await gateway.emit(SLUG, CALL, "call.ended", ENDED)
    await gateway.until(lambda: bool(gateway.commands_of("call.done")))


async def test_a_written_call_opens_on_the_state_its_last_conversation_left_before_on_call(
    gateway: FakeGateway, desk: Client
) -> None:
    gateway.carried[CALL] = {"passed": ["Nicolás"]}
    await started(gateway, "text")
    assert logged(gateway, "on_call.saw") == [{"passed": ["Nicolás"]}]
    assert cast("JsonObject", sent(gateway, "state.set")[0]["state"])["passed"] == ["Nicolás"]


async def test_a_spoken_call_opens_on_its_own_state_asking_for_none(
    gateway: FakeGateway, desk: Client
) -> None:
    gateway.carried[CALL] = {"passed": ["Nicolás"]}
    await started(gateway, "voice")
    assert logged(gateway, "on_call.saw") == [{"passed": []}]


async def test_on_end_reads_the_conversation_by_the_models_json_schema_and_parses_the_answer(
    gateway: FakeGateway, desk: Client
) -> None:
    gateway.reading = {"data": {"interested": True, "property": "Quinquela Martín 1200"}}
    await started(gateway, "text")
    await ended(gateway)
    assert gateway.read == [
        {
            "schema": Interest.model_json_schema(),
            "instructions": "Interest in one property.",
            "call": CALL,
        }
    ]
    last = cast("JsonObject", sent(gateway, "state.set")[-1]["state"])
    assert last["interest"] == "Quinquela Martín 1200"


# The gateway seals the call once told the hook ran: what the hook wrote has to reach it first.
async def test_what_on_end_wrote_is_sent_with_no_cause_before_call_done(
    gateway: FakeGateway, desk: Client
) -> None:
    gateway.reading = {"data": {"interested": True}}
    await started(gateway, "text")
    await ended(gateway)
    last = [one for one in gateway.received if one["type"] in ("state.set", "call.done")][-2:]
    assert [one["type"] for one in last] == ["state.set", "call.done"]
    assert "cause" not in cast("JsonObject", last[0]["data"])


async def test_a_refused_reading_fails_on_end_as_a_hook_that_raised_and_call_done_still_goes(
    gateway: FakeGateway, desk: Client
) -> None:
    gateway.reading = {"data": None, "refused": "QuotaExceeded", "message": "no messages left"}
    await started(gateway, "text")
    await ended(gateway)
    assert logged(gateway, "hook.failed") == [
        {"hook": "on_end", "error": "ExtractRefused", "message": "no messages left"}
    ]
    assert len(gateway.commands_of("call.done")) == 1


async def test_a_gateway_that_cannot_say_what_a_call_carries_on_opens_it_on_its_own_state(
    gateway: FakeGateway, caplog: pytest.LogCaptureFixture
) -> None:
    call = Call(CALL, nowhere, 0.0, nowhere)
    call.medium = "text"
    assert await carried_of(Client(gateway.url, "pk_wrong"), call) is None
    assert f"{CALL}: opens without the state of the conversation it carries on" in caplog.text


# A class that changed since the last conversation may not take its state: the call opens anyway.
async def test_a_state_the_class_no_longer_takes_opens_the_call_on_its_own_and_is_said(
    gateway: FakeGateway,
    desk: Client,
    caplog: pytest.LogCaptureFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def refusing(self: Desk, state: object) -> Desk:
        raise ValueError("no stage named closed")

    monkeypatch.setattr(Desk, "start_in", refusing)
    gateway.carried[CALL] = {"passed": ["Nicolás"]}
    await started(gateway, "text")
    assert logged(gateway, "on_call.saw") == [{"passed": []}]
    assert f"{CALL}: opens without the state of the conversation it carries on" in caplog.text
